import streamlit as st
import google.generativeai as genai
from PIL import Image
import json
from datetime import datetime
import os

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CookWithMate - AI Kitchen Assistant",
    page_icon="🍳",
    layout="wide"
)

# ==================================================
# HELPER FUNCTIONS
# ==================================================

def create_shopping_list(items, filename="shopping_list.txt"):
    """Creates a shopping list file"""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("SHOPPING LIST\n")
            f.write(f"Generated: {timestamp}\n")
            f.write("="*40 + "\n\n")
            
            for i, item in enumerate(items, 1):
                f.write(f"{i}. {item}\n")
            
            f.write("\n" + "="*40 + "\n")
            f.write(f"Total items: {len(items)}\n")
        
        return filename
        
    except Exception as e:
        st.error(f"Error creating shopping list: {e}")
        return None

def save_recipe(name, ingredients, steps, filename=None):
    """Saves a recipe to a text file"""
    try:
        if filename is None:
            filename = name.lower().replace(" ", "_").replace("/", "-") + ".txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"RECIPE: {name}\n")
            f.write("="*40 + "\n\n")
            
            f.write("INGREDIENTS:\n")
            for ingredient in ingredients:
                f.write(f"  - {ingredient}\n")
            
            f.write(f"\nINSTRUCTIONS:\n")
            f.write(steps)
            f.write("\n\n" + "="*40 + "\n")
        
        return filename
        
    except Exception as e:
        st.error(f"Error saving recipe: {e}")
        return None

# ==================================================
# MAIN APP
# ==================================================

# Title
st.title("🍳 CookWithMate")
st.subheader("Your AI-Powered Kitchen Assistant")
st.markdown("*Upload a photo of your fridge and get instant recipe suggestions!*")

st.divider()

# Sidebar for API key
with st.sidebar:
    st.header("⚙️ Settings")
    
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="Get your free API key from aistudio.google.com"
    )
    
    if api_key:
        st.success("✅ API Key configured!")
    else:
        st.warning("⚠️ Please enter your API key to continue")
    
    st.divider()
    
    st.markdown("""
    ### 📚 How to use:
    1. Enter your Gemini API key above
    2. Upload a photo of your fridge
    3. Click "Analyze & Suggest Recipes"
    4. Get recipe suggestions!
    5. Download shopping lists
    
    ### 🔧 Features:
    - 🔍 Computer Vision (identifies food)
    - 💬 NLP (understands & generates text)
    - 🤖 Agentic AI (creates shopping lists)
    """)

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📸 Upload Your Fridge Photo")
    
    uploaded_file = st.file_uploader(
        "Choose an image...",
        type=['jpg', 'jpeg', 'png'],
        help="Upload a clear photo of your fridge or pantry"
    )
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Your fridge", use_container_width=True)

with col2:
    st.header("🍽️ Recipe Suggestions")
    
    if uploaded_file and api_key:
        if st.button("🔍 Analyze & Suggest Recipes", type="primary", use_container_width=True):
            
            with st.spinner("🤖 AI is analyzing your fridge..."):
                try:
                    # Configure Gemini
                    genai.configure(api_key=api_key)
                    
                    # Define tools
                    tools = [
                        genai.protos.Tool(
                            function_declarations=[
                                genai.protos.FunctionDeclaration(
                                    name='create_shopping_list',
                                    description='Creates a shopping list file with items to buy',
                                    parameters=genai.protos.Schema(
                                        type=genai.protos.Type.OBJECT,
                                        properties={
                                            'items': genai.protos.Schema(
                                                type=genai.protos.Type.ARRAY,
                                                items=genai.protos.Schema(type=genai.protos.Type.STRING),
                                                description='List of items to add to shopping list'
                                            ),
                                            'filename': genai.protos.Schema(
                                                type=genai.protos.Type.STRING,
                                                description='Filename for the shopping list (optional)'
                                            )
                                        },
                                        required=['items']
                                    )
                                )
                            ]
                        )
                    ]
                    
                    # Create model
                    model = genai.GenerativeModel('gemini-2.5-flash', tools=tools)
                    chat = model.start_chat()
                    
                    # Send request
                    response = chat.send_message([
                        """Look at this fridge image. 
                        
                        1. Identify all food items you can see
                        2. Suggest 3 practical recipes I can make
                        3. If there are missing ingredients, create a shopping list
                        
                        Format your response clearly with headers.""",
                        image
                    ])
                    
                    # Process response
                    shopping_list_file = None
                    
                    for part in response.parts:
                        if part.text:
                            st.markdown(part.text)
                        elif fn := part.function_call:
                            if fn.name == 'create_shopping_list':
                                items = list(fn.args['items'])
                                filename = fn.args.get('filename', 'shopping_list.txt')
                                
                                shopping_list_file = create_shopping_list(items, filename)
                                
                                if shopping_list_file:
                                    st.success(f"✅ Shopping list created!")
                    
                    # Download buttons
                    if shopping_list_file and os.path.exists(shopping_list_file):
                        st.divider()
                        with open(shopping_list_file, 'r', encoding='utf-8') as f:
                            st.download_button(
                                label="📥 Download Shopping List",
                                data=f.read(),
                                file_name=shopping_list_file,
                                mime="text/plain",
                                use_container_width=True
                            )
                    
                except Exception as e:
                    st.error(f"❌ Error: {e}")
                    st.info("💡 Make sure your API key is correct and you have internet connection")
    
    elif not api_key:
        st.info("👈 Please enter your API key in the sidebar to get started")
    
    elif not uploaded_file:
        st.info("👈 Please upload a fridge photo to begin")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>Built with ❤️ using Gemini AI, Streamlit, and Python</p>
    <p>Demonstrates: Computer Vision 🔍 | NLP 💬 | Agentic AI 🤖</p>
</div>
""", unsafe_allow_html=True)
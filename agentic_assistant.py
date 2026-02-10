import google.generativeai as genai
from PIL import Image
import json
from datetime import datetime
from config import GEMINI_API_KEY
import os

genai.configure(api_key=GEMINI_API_KEY)

# ==================================================
# DEFINE TOOLS (Functions the AI can call)
# ==================================================

def create_shopping_list(items, filename="shopping_list.txt"):
    """
    Creates a shopping list file
    
    Args:
        items: List of items to buy
        filename: Name of file to save
    
    Returns:
        Success message with filename
    """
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
        
        return f"Shopping list saved to {filename}"
        
    except Exception as e:
        return f"Error creating shopping list: {e}"


def save_recipe(name, ingredients, steps, filename=None):
    """
    Saves a recipe to a text file
    
    Args:
        name: Recipe name
        ingredients: List of ingredients
        steps: Cooking instructions
        filename: Optional custom filename
    
    Returns:
        Success message
    """
    try:
        if filename is None:
            # Clean filename from recipe name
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
        
        return f"Recipe '{name}' saved to {filename}"
        
    except Exception as e:
        return f"Error saving recipe: {e}"


# ==================================================
# DECLARE TOOLS TO GEMINI
# ==================================================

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
            ),
            genai.protos.FunctionDeclaration(
                name='save_recipe',
                description='Saves a recipe to a text file',
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={
                        'name': genai.protos.Schema(type=genai.protos.Type.STRING, description='Recipe name'),
                        'ingredients': genai.protos.Schema(
                            type=genai.protos.Type.ARRAY,
                            items=genai.protos.Schema(type=genai.protos.Type.STRING),
                            description='List of ingredients'
                        ),
                        'steps': genai.protos.Schema(type=genai.protos.Type.STRING, description='Cooking instructions')
                    },
                    required=['name', 'ingredients', 'steps']
                )
            )
        ]
    )
]

# ==================================================
# CREATE MODEL WITH TOOLS
# ==================================================

model_manual = genai.GenerativeModel('gemini-2.5-flash', tools=tools)

# ==================================================
# MAIN WORKFLOW
# ==================================================

print("🤖 AGENTIC KITCHEN ASSISTANT")
print("="*50 + "\n")

# Load image
print("📸 Loading fridge image...")
img = Image.open('fridge.jpg')

# Start conversation
chat = model_manual.start_chat()

# Send initial request with image
print("🔍 Analyzing fridge and planning actions...")
print("-"*50)

response = chat.send_message([
    """Look at this fridge image. 
    
    1. Identify all food items
    2. Suggest 2 recipes I can make
    3. Create a shopping list for any missing ingredients
    
    Use the available functions when appropriate!""",
    img
])

# Handle the response
print("\n🤖 GEMINI'S RESPONSE:")
print("-"*50)

# Process each part of the response
for part in response.parts:
    if part.text:
        # Regular text response
        print(part.text)
    elif fn := part.function_call:
        # Gemini wants to call a function!
        print(f"\n🔧 Calling function: {fn.name}")
        print(f"   Parameters: {dict(fn.args)}")
        
        # Actually execute the function
        if fn.name == 'create_shopping_list':
            result = create_shopping_list(
                items=list(fn.args['items']),
                filename=fn.args.get('filename', 'shopping_list.txt')
            )
            print(f"   {result}")
            
            # Send function result back to Gemini
            response = chat.send_message(
                genai.protos.Content(
                    parts=[genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=fn.name,
                            response={'result': result}
                        )
                    )]
                )
            )
            
        elif fn.name == 'save_recipe':
            result = save_recipe(
                name=fn.args['name'],
                ingredients=list(fn.args['ingredients']),
                steps=fn.args['steps']
            )
            print(f"   {result}")
            
            # Send function result back to Gemini
            response = chat.send_message(
                genai.protos.Content(
                    parts=[genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=fn.name,
                            response={'result': result}
                        )
                    )]
                )
            )

print("\n" + "-"*50)

# Check what files were created
print("\n📁 FILES CREATED:")
for file in os.listdir('.'):
    if file.endswith('.txt') and file not in ['requirements.txt', 'README.md']:
        print(f"   ✅ {file}")
        
        # Show first few lines of each file
        with open(file, 'r', encoding='utf-8') as f:
            print(f"      Preview: {f.readline().strip()}")

print("\n" + "="*50)
print("✅ Agentic workflow complete!")
print("\n💡 TIP: Open the .txt files to see what was created!")
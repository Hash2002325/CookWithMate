import google.generativeai as genai
from PIL import Image
import json
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

# Rest of your code stays the same...



# Create model
model = genai.GenerativeModel('gemini-2.5-flash')

# Open image
print("📸 Loading your fridge image...")
img = Image.open('fridge.jpg')

# STEP 1: Detect food items (structured output)
print("🔍 Analyzing contents...")
detect_prompt = """Look at this fridge image and list ALL food items you see.
Return ONLY valid JSON in this exact format (no markdown, no extra text):
{
  "items": ["item1", "item2", "item3"]
}"""

response1 = model.generate_content([detect_prompt, img])

# Parse the JSON response
try:
    # Clean the response (remove markdown if present)
    text = response1.text.strip()
    if text.startswith('```'):
        # Remove markdown code blocks
        text = text.split('```')[1]
        if text.startswith('json'):
            text = text[4:]
    
    items_data = json.loads(text.strip())
    items = items_data['items']
    
    print(f"✅ Found {len(items)} items:")
    for item in items:
        print(f"   - {item}")
    
except json.JSONDecodeError as e:
    print("⚠️ Could not parse JSON. Raw response:")
    print(response1.text)
    print("\nTrying to continue anyway...")
    items = ["milk", "eggs", "cheese"]  # Fallback

print("\n" + "="*50)

# STEP 2: Suggest recipes based on detected items
print("👨‍🍳 Generating recipe suggestions...")
recipe_prompt = f"""Based on these ingredients available: {', '.join(items)}

Suggest 3 recipes I can make. For each recipe:
1. Use mostly items from the list
2. Mention which common ingredients I might need (like salt, oil, etc.)
3. Keep it practical and simple

Return ONLY valid JSON in this format (no markdown):
{{
  "recipes": [
    {{
      "name": "Recipe Name",
      "main_ingredients": ["ingredient1", "ingredient2"],
      "missing_items": ["item1", "item2"],
      "difficulty": "easy/medium/hard",
      "cooking_time": "X minutes"
    }}
  ]
}}"""

response2 = model.generate_content(recipe_prompt)

# Parse recipe response
try:
    text = response2.text.strip()
    if text.startswith('```'):
        text = text.split('```')[1]
        if text.startswith('json'):
            text = text[4:]
    
    recipes_data = json.loads(text.strip())
    
    print("\n🍽️ RECIPE SUGGESTIONS:")
    print("="*50)
    
    for i, recipe in enumerate(recipes_data['recipes'], 1):
        print(f"\n{i}. {recipe['name']}")
        print(f"   ⏱️  Time: {recipe['cooking_time']}")
        print(f"   📊 Difficulty: {recipe['difficulty']}")
        print(f"   🥘 Main ingredients: {', '.join(recipe['main_ingredients'])}")
        if recipe['missing_items']:
            print(f"   🛒 You'll need: {', '.join(recipe['missing_items'])}")
        else:
            print(f"   ✅ You have everything!")
    
    print("\n" + "="*50)
    print("✅ Recipe suggestions complete!")
    
except json.JSONDecodeError as e:
    print("⚠️ Could not parse recipes JSON. Raw response:")
    print(response2.text)
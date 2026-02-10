import google.generativeai as genai
from PIL import Image
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

print("Loading image...")
img = Image.open('fridge.jpg')

print("Sending to Gemini...")
response = model.generate_content([
    "Look at this image carefully. List all the food items you can see. Be specific and detailed.",
    img
])

print("-" * 50)
print("GEMINI'S ANALYSIS:")
print("-" * 50)
print(response.text)
print("-" * 50)
print("✅ Image analysis complete!")
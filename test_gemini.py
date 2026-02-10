import google.generativeai as genai
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.5-flash')

print("Testing Gemini API...")
print("-" * 50)

response = model.generate_content("Hello! Can you introduce yourself and confirm you're working?")

print(response.text)
print("-" * 50)
print("✅ Success! Gemini is working!")
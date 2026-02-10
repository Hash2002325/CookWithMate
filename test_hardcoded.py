import google.generativeai as genai

# Hardcode the NEW key directly
api_key = "AIzaSyDnABknYpkE7if_64BrmNa8VD-X54p1cxI"

print(f"Testing with key: {api_key[:20]}...")

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

response = model.generate_content("Say hello!")
print(response.text)
print("✅ Key works!")
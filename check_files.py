import os

print("📁 Checking files in current directory...")
print("="*50)

# List all files
print("\nAll files:")
for file in os.listdir('.'):
    file_path = os.path.abspath(file)
    if os.path.isfile(file):
        size = os.path.getsize(file)
        print(f"  {file} - {size} bytes")

print("\n" + "="*50)

# Check specifically for shopping_list.txt
if os.path.exists('shopping_list.txt'):
    print("\n✅ shopping_list.txt EXISTS!")
    
    # Check file size
    size = os.path.getsize('shopping_list.txt')
    print(f"   Size: {size} bytes")
    
    # Try to read it
    print("\n📄 Contents:")
    print("-"*50)
    try:
        with open('shopping_list.txt', 'r', encoding='utf-8') as f:
            content = f.read()
            if content:
                print(content)
            else:
                print("⚠️ File is EMPTY!")
    except Exception as e:
        print(f"❌ Error reading file: {e}")
    print("-"*50)
else:
    print("\n❌ shopping_list.txt NOT FOUND!")
    print("   This means the function didn't execute properly.")
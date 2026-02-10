from datetime import datetime

def create_shopping_list(items, filename="shopping_list.txt"):
    """Creates a shopping list file"""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        print(f"📝 Creating file: {filename}")
        print(f"   Items: {items}")
        
        # Open with UTF-8 encoding
        with open(filename, 'w', encoding='utf-8') as f:
            print("   Writing header...")
            f.write("SHOPPING LIST\n")  # Removed emoji temporarily
            f.write(f"Generated: {timestamp}\n")
            f.write("="*40 + "\n\n")
            
            print("   Writing items...")
            for i, item in enumerate(items, 1):
                f.write(f"{i}. {item}\n")
            
            print("   Writing footer...")
            f.write("\n" + "="*40 + "\n")
            f.write(f"Total items: {len(items)}\n")
        
        print("✅ File written successfully!")
        return f"Shopping list saved to {filename}"
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return f"Error: {e}"


# Test it
print("Testing shopping list creation...")
print("="*50)

test_items = ['Garlic', 'Balsamic Vinegar', 'Olive Oil']
result = create_shopping_list(test_items, 'test_shopping.txt')

print("\n" + "="*50)
print(f"Result: {result}")

# Check if file was created
import os
if os.path.exists('test_shopping.txt'):
    size = os.path.getsize('test_shopping.txt')
    print(f"\n✅ File exists! Size: {size} bytes")
    
    # Read and display
    with open('test_shopping.txt', 'r', encoding='utf-8') as f:
        print("\n📄 Contents:")
        print("-"*50)
        print(f.read())
        print("-"*50)
else:
    print("\n❌ File NOT created!")
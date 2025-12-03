import sys
import os

# Add the current directory to sys.path to make sure imports work
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

try:
    print("Importing agent.py...")
    from potential import agent
    print("Successfully imported agent.py")

    print("Checking root_agent tools...")
    if not agent.root_agent.tools:
        print("ERROR: root_agent has no tools!")
        sys.exit(1)
    
    tools = agent.root_agent.tools[0]
    print(f"Tools found: {tools}")
    
    print("Checking tool methods...")
    required_methods = ['analyze_image', 'find_image', 'generate_copy', 'brand_image', 'publish_content']
    for method in required_methods:
        if hasattr(tools, method):
            print(f"Method {method} exists.")
        else:
            print(f"ERROR: Method {method} missing!")
            sys.exit(1)

    print("All checks passed!")

except ImportError as e:
    print(f"ImportError: {e}")
    sys.exit(1)
except Exception as e:
    print(f"An error occurred: {e}")
    sys.exit(1)

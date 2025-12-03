import sys
import os
import logging

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.orchestrator import Orchestrator

# Setup logging
logging.basicConfig(level=logging.INFO)

def test_pipeline():
    print("Testing Pipeline...")
    
    # Create dummy image and logo
    from PIL import Image
    img = Image.new('RGB', (100, 100), color = 'red')
    img.save('test_product.jpg')
    
    logo = Image.new('RGBA', (20, 20), color = 'blue')
    logo.save('test_logo.png')
    
    orchestrator = Orchestrator()
    
    try:
        results = orchestrator.run_campaign(
            product_description="Test Product",
            image_path="test_product.jpg",
            logo_path="test_logo.png"
        )
        
        print("Pipeline finished successfully!")
        print("Keys in result:", results.keys())
        print("Copy FB:", results['copy'].facebook_text)
        
        # Cleanup
        if os.path.exists('test_product.jpg'): os.remove('test_product.jpg')
        if os.path.exists('test_logo.png'): os.remove('test_logo.png')
        if os.path.exists('test_product_branded.jpg'): os.remove('test_product_branded.jpg')
        
    except Exception as e:
        print(f"Pipeline failed: {e}")
        raise e

if __name__ == "__main__":
    test_pipeline()

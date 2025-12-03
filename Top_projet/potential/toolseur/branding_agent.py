from PIL import Image, ImageOps
import json
import os
import logging
import requests
from io import BytesIO

logger = logging.getLogger(__name__)

CONFIG_FILE = "branding_config.json"

def apply_branding_tool(image_source: str, platform: str) -> str:
    """
    Applies branding (logo, resizing) to an image.
    Args:
        image_source: Path or URL of the image.
        platform: 'facebook', 'instagram', 'whatsapp'.
    """
    try:
        # 1. Load Configuration
        from utils.database import DatabaseManager
        db = DatabaseManager()
        config = db.get_branding_config()
        
        if not config:
            return json.dumps({"error": "Branding configuration not found. Please configure in the sidebar."})
            
        logo_path = config.get("logo_path")
        
        # 2. Load Image
        if image_source.startswith("http"):
            response = requests.get(image_source)
            img = Image.open(BytesIO(response.content))
        else:
            if not os.path.exists(image_source):
                return json.dumps({"error": f"Image not found: {image_source}"})
            img = Image.open(image_source)
            
        # 3. Resize based on Platform
        target_size = (1080, 1080) # Default Instagram
        if platform.lower() == "facebook":
            target_size = (1200, 630)
        elif platform.lower() == "whatsapp":
            target_size = (800, 800)
            
        # Resize/Crop to fill
        img = ImageOps.fit(img, target_size, method=Image.Resampling.LANCZOS)
        
        # 4. Apply Logo
        if logo_path and os.path.exists(logo_path):
            logo = Image.open(logo_path)
            # Resize logo to be 15% of image width
            logo_width = int(target_size[0] * 0.15)
            logo_ratio = logo.width / logo.height
            logo_height = int(logo_width / logo_ratio)
            logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
            
            # Position: Bottom Right with padding
            padding = 20
            position = (target_size[0] - logo_width - padding, target_size[1] - logo_height - padding)
            
            # Handle transparency if needed
            if logo.mode != 'RGBA':
                logo = logo.convert('RGBA')
            
            img.paste(logo, position, logo)
            
        # 5. Save Output
        output_filename = f"processed_{platform}_{os.path.basename(image_source)}"
        if image_source.startswith("http"):
             output_filename = f"processed_{platform}_web_image.jpg"
             
        output_path = os.path.join("output", output_filename)
        os.makedirs("output", exist_ok=True)
        
        img.save(output_path)
        
        return json.dumps({
            "status": "success",
            "platform": platform,
            "processed_image_path": output_path
        })
        
    except Exception as e:
        return json.dumps({"error": str(e)})

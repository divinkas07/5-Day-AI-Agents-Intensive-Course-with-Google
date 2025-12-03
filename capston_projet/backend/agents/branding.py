from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
from PIL import Image, ImageOps
import io

router = APIRouter()

class BrandingRequest(BaseModel):
    image_url: str
    platform: str # facebook, instagram, whatsapp

class BrandingResult(BaseModel):
    processed_image_url: str

# Helper function to resize and brand image
def process_image(image_bytes: bytes, platform: str) -> bytes:
    image = Image.open(io.BytesIO(image_bytes))
    
    # Resize logic based on platform
    if platform == "instagram":
        target_size = (1080, 1080)
    elif platform == "facebook":
        target_size = (1200, 630)
    else:
        target_size = (800, 800)
        
    # Resize and crop (simple implementation)
    processed_image = ImageOps.fit(image, target_size, method=Image.Resampling.LANCZOS)
    
    # Add logo overlay (mock logic - just drawing a rectangle for now or assuming logo exists)
    # In real app, load logo from file and paste it
    # logo = Image.open("logo.png")
    # processed_image.paste(logo, (50, 50), logo)
    
    output = io.BytesIO()
    processed_image.save(output, format="JPEG")
    return output.getvalue()

@router.post("/process", response_model=BrandingResult)
async def brand_image(file: UploadFile = File(...), platform: str = "instagram"):
    try:
        content = await file.read()
        processed_content = process_image(content, platform)
        
        # In reality, save to S3 or local static folder and return URL
        # For now, just return a mock URL
        return BrandingResult(processed_image_url=f"http://localhost:8000/static/processed_{platform}.jpg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from pydantic import BaseModel
from typing import List, Optional, Dict

class VisionAnalysis(BaseModel):
    product_type: str
    foreign_logos: List[str]
    has_watermark: bool
    visual_features: str

class CopywritingInput(BaseModel):
    description: str
    tone: str
    platform: str # facebook, instagram, whatsapp

class CopywritingOutput(BaseModel):
    text: str
    hashtags: List[str] = []

class SearchInput(BaseModel):
    query: str

class SearchResult(BaseModel):
    image_url: str
    source: str

class BrandingInput(BaseModel):
    image_url: str
    platform: str

class BrandingOutput(BaseModel):
    processed_image_url: str

class PublicationInput(BaseModel):
    text: str
    image_url: str
    platform: str

class PublicationOutput(BaseModel):
    post_id: str
    status: str

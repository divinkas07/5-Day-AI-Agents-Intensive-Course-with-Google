from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import datetime

router = APIRouter()

class PublicationRequest(BaseModel):
    text: str
    image_url: str
    platforms: List[str] # facebook, instagram, whatsapp
    scheduled_time: Optional[datetime.datetime] = None

class PublicationResult(BaseModel):
    success: bool
    post_ids: dict
    message: str

# Mock function for Meta API
def publish_to_meta_mock(platform: str, text: str, image_url: str) -> str:
    # In reality, use requests to call Graph API
    return f"mock_post_id_{platform}_{datetime.datetime.now().timestamp()}"

@router.post("/publish", response_model=PublicationResult)
async def publish_content(request: PublicationRequest):
    try:
        post_ids = {}
        for platform in request.platforms:
            post_id = publish_to_meta_mock(platform, request.text, request.image_url)
            post_ids[platform] = post_id
            
        return PublicationResult(
            success=True,
            post_ids=post_ids,
            message="Content published successfully (mock)"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

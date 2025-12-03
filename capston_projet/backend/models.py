from pydantic import BaseModel
from typing import Optional, List

class ProductInput(BaseModel):
    description: str
    tone: str = "pro"  # pro, jeune, luxe, local
    image_url: Optional[str] = None

class CopywritingOutput(BaseModel):
    facebook_text: str
    instagram_text: str
    whatsapp_text: str

class AgentStatus(BaseModel):
    agent_name: str
    status: str
    message: str

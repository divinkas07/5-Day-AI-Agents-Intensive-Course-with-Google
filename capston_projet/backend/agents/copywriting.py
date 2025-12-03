from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os
from typing import Optional
# import google.generativeai as genai # Uncomment when ready
# from openai import OpenAI # Uncomment when ready

from models import ProductInput, CopywritingOutput

router = APIRouter()

# Mock function to simulate LLM call
def generate_copy_mock(description: str, tone: str, platform: str) -> str:
    emojis = {
        "pro": "👔 📈",
        "jeune": "🔥 🚀",
        "luxe": "✨ 💎",
        "local": "🏡 🌿"
    }
    
    tone_emoji = emojis.get(tone, "✨")
    
    if platform == "facebook":
        return f"📢 [FACEBOOK] Découvrez notre nouveau produit : {description}. \n\nC'est la solution idéale pour vous ! {tone_emoji}\n\n👉 Cliquez ici pour en savoir plus !"
    elif platform == "instagram":
        return f"[INSTA] {description} {tone_emoji} \n\n#nouveau #produit #trend"
    elif platform == "whatsapp":
        return f"Salut ! 👋 Regarde ça : {description} {tone_emoji}. Intéressé ?"
    return ""

@router.post("/generate", response_model=CopywritingOutput)
async def generate_copy(input_data: ProductInput):
    try:
        # In a real implementation, we would call the LLM here
        # prompt = f"Write a {input_data.tone} post for {platform} about: {input_data.description}"
        # response = llm.generate(prompt)
        
        fb_text = generate_copy_mock(input_data.description, input_data.tone, "facebook")
        insta_text = generate_copy_mock(input_data.description, input_data.tone, "instagram")
        wa_text = generate_copy_mock(input_data.description, input_data.tone, "whatsapp")
        
        return CopywritingOutput(
            facebook_text=fb_text,
            instagram_text=insta_text,
            whatsapp_text=wa_text
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

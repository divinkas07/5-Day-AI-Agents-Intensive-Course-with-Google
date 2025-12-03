from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
from src.models.data_models import CopywritingOutput
import logging
import json

logger = logging.getLogger(__name__)

def generate_text_tool(description: str, tone: str, platform: str) -> str:
    """
    Generates marketing text based on description, tone, and platform.
    
    Args:
        description (str): Product description.
        tone (str): Desired tone (pro, jeune, luxe, local).
        platform (str): Target platform (facebook, instagram, whatsapp).
        
    Returns:
        str: JSON string with generated text and hashtags.
    """
    # Mock logic for now, in reality this tool might just format the prompt for the LLM 
    # or call another specialized service. 
    # But since the Agent IS the LLM, the tool here is a bit redundant unless it does something external.
    # However, to follow the pattern, let's say this tool fetches specific platform constraints or templates.
    
    emojis = {
        "pro": "👔 📈",
        "jeune": "🔥 🚀",
        "luxe": "✨ 💎",
        "local": "🏡 🌿"
    }
    tone_emoji = emojis.get(tone, "✨")
    
    text = ""
    hashtags = []
    
    if platform == "facebook":
        text = f"📢 [FACEBOOK] {description} {tone_emoji}. Cliquez ici !"
        hashtags = ["#promo", "#facebook"]
    elif platform == "instagram":
        text = f"[INSTA] {description} {tone_emoji}"
        hashtags = ["#instagood", "#trend", "#new"]
    elif platform == "whatsapp":
        text = f"Salut ! {description} {tone_emoji}"
        hashtags = []
        
    return json.dumps({
        "text": text,
        "hashtags": hashtags
    })

class CopywritingAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        
        tools = [
            AgentTool(
                name="generate_marketing_text",
                func=generate_text_tool,
                description="Generate marketing text. Input: description, tone, platform."
            )
        ]
        
        super().__init__(model=model, tools=tools)
        
    def generate_copy(self, description: str, tone: str, platform: str) -> CopywritingOutput:
        prompt = f"""
        Generate marketing copy for:
        Product: {description}
        Tone: {tone}
        Platform: {platform}
        
        Use the 'generate_marketing_text' tool to get the base content.
        Return the result as a JSON object matching CopywritingOutput:
        {{
            "text": "...",
            "hashtags": ["..."]
        }}
        """
        
        response = self.run(prompt)
        
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            import re
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                return CopywritingOutput(**data)
            else:
                return CopywritingOutput(text=text, hashtags=[])
        except Exception as e:
            logger.error(f"Error parsing CopywritingAgent response: {e}")
            return CopywritingOutput(text="Error generating copy", hashtags=[])

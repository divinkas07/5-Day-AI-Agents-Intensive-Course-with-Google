from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
from src.models.data_models import BrandingOutput
import logging
import json

logger = logging.getLogger(__name__)

def process_image_tool(image_url: str, platform: str) -> str:
    """
    Applies branding and resizing to an image.
    """
    # Mock processing
    return json.dumps({
        "processed_image_url": f"{image_url}_processed_for_{platform}.jpg"
    })

class BrandingAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [
            AgentTool(
                name="process_image",
                func=process_image_tool,
                description="Process image for branding. Input: image_url, platform."
            )
        ]
        super().__init__(model=model, tools=tools)
        
    def process(self, image_url: str, platform: str) -> BrandingOutput:
        prompt = f"""
        Process this image for {platform}: {image_url}
        Use the 'process_image' tool.
        Return result as JSON:
        {{
            "processed_image_url": "..."
        }}
        """
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            import re
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                return BrandingOutput(**data)
            else:
                return BrandingOutput(processed_image_url="")
        except Exception:
            return BrandingOutput(processed_image_url="")

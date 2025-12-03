from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
from src.models.data_models import PublicationOutput
import logging
import json
import datetime

logger = logging.getLogger(__name__)

def publish_post_tool(text: str, image_url: str, platform: str) -> str:
    """
    Publishes a post to the specified platform.
    """
    # Mock publication
    post_id = f"post_{platform}_{datetime.datetime.now().timestamp()}"
    return json.dumps({
        "post_id": post_id,
        "status": "Published"
    })

class PublicationAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [
            AgentTool(
                name="publish_post",
                func=publish_post_tool,
                description="Publish post. Input: text, image_url, platform."
            )
        ]
        super().__init__(model=model, tools=tools)
        
    def publish(self, text: str, image_url: str, platform: str) -> PublicationOutput:
        prompt = f"""
        Publish this post to {platform}:
        Text: {text}
        Image: {image_url}
        
        Use the 'publish_post' tool.
        Return result as JSON:
        {{
            "post_id": "...",
            "status": "..."
        }}
        """
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            import re
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                return PublicationOutput(**data)
            else:
                return PublicationOutput(post_id="", status="Error")
        except Exception:
            return PublicationOutput(post_id="", status="Error")

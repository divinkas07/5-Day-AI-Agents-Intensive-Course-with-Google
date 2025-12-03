from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
import json
import os
import datetime
import logging

logger = logging.getLogger(__name__)

LOG_FILE = "publication_history.json"

def publish_post_tool(platform: str, text: str, image_path: str) -> str:
    """
    Simulates publishing a post to a social media platform.
    """
    try:
        # Simulate API Latency
        import time
        time.sleep(1)
        
        # Generate Mock ID
        post_id = f"post_{platform.lower()}_{int(datetime.datetime.now().timestamp())}"
        
        # Log the publication
        from utils.database import DatabaseManager
        db = DatabaseManager()
        db.log_publication(post_id, platform, text, image_path, "Published (Simulated)")
            
        return json.dumps({
            "status": "success",
            "post_id": post_id,
            "message": f"Successfully published to {platform}"
        })
        
    except Exception as e:
        return json.dumps({"error": str(e)})

class PublicationAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        instruction = """
        You are an expert Social Media Manager Agent.
        Your goal is to publish content to the specified platform using the 'publish_post' tool.
        
        You must:
        1. Receive the text, image path, and platform.
        2. Call the tool.
        3. Return the confirmation JSON.
        """
        
        model = Gemini(model=model_name)
        
        tools = [
            publish_post_tool
        ]
        
        super().__init__(
            model=model,
            name="Publisher",
            description="Publishes content to social media.",
            instruction=instruction,
            tools=tools
        )

    def publish(self, platform: str, text: str, image_path: str) -> dict:
        prompt = f"""
        Publish this now:
        Platform: {platform}
        Text: {text}
        Image: {image_path}
        """
        
        response = self.run(prompt)
        
        try:
            text_response = response.text if hasattr(response, 'text') else str(response)
            text_response = text_response.replace("```json", "").replace("```", "").strip()
            
            import re
            match = re.search(r'(\{.*\})', text_response, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            else:
                # If tool output is direct
                return {"raw": text_response}
        except Exception as e:
            return {"error": str(e)}

from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
from src.models.data_models import SearchResult
import logging
import json

logger = logging.getLogger(__name__)

def search_images_tool(query: str) -> str:
    """
    Searches for images based on a query.
    """
    # Mock results
    results = [
        {"image_url": "https://example.com/img1.jpg", "source": "Unsplash"},
        {"image_url": "https://example.com/img2.jpg", "source": "Pexels"}
    ]
    return json.dumps(results)

class SearchAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [
            AgentTool(
                name="search_images",
                func=search_images_tool,
                description="Search for images. Input: query string."
            )
        ]
        super().__init__(model=model, tools=tools)
        
    def search(self, query: str) -> SearchResult:
        prompt = f"""
        Find a suitable image for: {query}
        Use the 'search_images' tool.
        Return the best image as a JSON object matching SearchResult:
        {{
            "image_url": "...",
            "source": "..."
        }}
        """
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            import re
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                return SearchResult(**data)
            else:
                return SearchResult(image_url="", source="Error")
        except Exception:
            return SearchResult(image_url="", source="Error")

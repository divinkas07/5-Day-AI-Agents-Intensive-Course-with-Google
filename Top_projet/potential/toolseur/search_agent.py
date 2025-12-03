from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
import json
import logging
import random

logger = logging.getLogger(__name__)

def google_image_search_tool(query: str) -> str:
    """
    Simulates a Google Image Search.
    In a real production environment, this would call the Google Custom Search JSON API.
    """
    logger.info(f"Searching Google Images for: {query}")
    
    # Mock Results (using Unsplash/Pexels placeholders for demo purposes)
    # These represent "found" images from the web
    mock_images = [
        {"url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff", "source": "google_images", "title": "Red Nike Shoes"},
        {"url": "https://images.unsplash.com/photo-1549298916-b41d501d3772", "source": "google_images", "title": "Running Shoes"},
        {"url": "https://images.unsplash.com/photo-1560769629-975ec94e6a86", "source": "google_images", "title": "Formal Shoes"},
        {"url": "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a", "source": "google_images", "title": "Sneakers"}
    ]
    
    # Shuffle to simulate different results
    random.shuffle(mock_images)
    return json.dumps(mock_images[:3])

def filter_images_tool(images_json: str) -> str:
    """
    Filters images for watermarks, logos, and quality.
    Input: JSON string of list of image objects.
    """
    try:
        images = json.loads(images_json)
        filtered = []
        for img in images:
            # Mock Logic: Randomly reject some images to simulate filtering
            # In reality, we would download the image and pass it to VisionAgent
            
            # Let's say we reject if "Formal" is in title just for demo logic
            if "Formal" in img['title']:
                img['rejected'] = True
                img['reason'] = "Style mismatch (Mock)"
            else:
                img['rejected'] = False
                filtered.append(img)
                
        return json.dumps(filtered)
    except Exception as e:
        return json.dumps({"error": str(e)})



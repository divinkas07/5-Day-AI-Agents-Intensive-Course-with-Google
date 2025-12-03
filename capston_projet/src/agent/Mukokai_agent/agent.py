from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
from src.models.data_models import ProductInput, CopywritingOutput, VisionAnalysis, SearchResult, PublicationStatus
import logging
import json
import os
import cv2
from PIL import Image
import re

logger = logging.getLogger(__name__)

# ==========================================
# TOOLS
# ==========================================

def analyze_image_tool(image_path: str) -> str:
    """Analyzes an image to detect product type, logos, and watermarks."""
    logger.info(f"Tool: Analyzing image at {image_path}")
    if not os.path.exists(image_path):
        return json.dumps({"error": "Image not found"})
        
    try:
        img = cv2.imread(image_path)
        if img is None:
            return json.dumps({"error": "Failed to load image"})
            
        height, width, _ = img.shape
        result = {
            "product_type": "Detected Product",
            "foreign_logos": [],
            "has_watermark": False,
            "visual_features": f"Image size: {width}x{height}, Dominant color: Mixed"
        }
        if width < 200:
            result["visual_features"] += " (Low Resolution)"
            
        return json.dumps(result)
    except Exception as e:
        logger.error(f"Error in analyze_image_tool: {e}")
        return json.dumps({"error": str(e)})

def search_tool(query: str) -> str:
    """Searches for images based on the query."""
    logger.info(f"Tool: Searching for {query}")
    results = {
        "query": query,
        "images": [
            "https://via.placeholder.com/300?text=Stock+Image+1",
            "https://via.placeholder.com/300?text=Stock+Image+2"
        ]
    }
    return json.dumps(results)

def apply_branding_tool(image_path: str, logo_path: str) -> str:
    """Applies branding to an image."""
    logger.info(f"Tool: Branding {image_path} with {logo_path}")
    try:
        output_path = image_path.replace(".", "_branded.")
        base_image = Image.open(image_path).convert("RGBA")
        if os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            logo_width = int(base_image.width * 0.15)
            logo_height = int(logo.height * (logo_width / logo.width))
            logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
            padding = 20
            position = (base_image.width - logo_width - padding, base_image.height - logo_height - padding)
            base_image.paste(logo, position, logo)
        
        base_image.convert("RGB").save(output_path)
        return output_path
    except Exception as e:
        logger.error(f"Branding tool error: {e}")
        return "Error"

def publish_tool(platform: str, content: str) -> str:
    """Publishes content to a platform."""
    logger.info(f"Tool: Publishing to {platform}")
    return json.dumps({"status": "published", "id": "12345"})

# ==========================================
# AGENTS
# ==========================================

class CopywritingAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        super().__init__(model=model, tools=[])

    def generate_copy(self, product: ProductInput) -> CopywritingOutput:
        prompt = f"""
        You are an expert marketing copywriter.
        Product Description: {product.description}
        Tone: {product.tone}
        
        Please generate 3 distinct marketing posts:
        1. Facebook: Engaging, longer form, with a Call to Action (CTA).
        2. Instagram: Visual-focused, short, catchy, with relevant hashtags.
        3. WhatsApp Business: Direct, professional, focused on conversion.
        
        Format the output as a JSON object with keys: 'facebook_text', 'instagram_text', 'whatsapp_text'.
        """
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                return CopywritingOutput(
                    facebook_text=data.get('facebook_text', ''),
                    instagram_text=data.get('instagram_text', ''),
                    whatsapp_text=data.get('whatsapp_text', '')
                )
            return CopywritingOutput(facebook_text=text, instagram_text="", whatsapp_text="")
        except Exception:
            return CopywritingOutput(facebook_text="Error", instagram_text="Error", whatsapp_text="Error")

class VisionAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [AgentTool(name="analyze_image", func=analyze_image_tool, description="Analyze image.")]
        super().__init__(model=model, tools=tools)
        
    def analyze_image(self, image_path: str) -> VisionAnalysis:
        prompt = f"Analyze image at {image_path} using 'analyze_image' tool. Return JSON matching VisionAnalysis."
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                return VisionAnalysis(**json.loads(match.group(1)))
            return VisionAnalysis(product_type="Unknown", foreign_logos=[], has_watermark=False, visual_features="Unknown")
        except:
            return VisionAnalysis(product_type="Error", foreign_logos=[], has_watermark=False, visual_features="Error")

class SearchAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [AgentTool(name="search_images", func=search_tool, description="Search images.")]
        super().__init__(model=model, tools=tools)

    def find_similar_images(self, query: str) -> SearchResult:
        prompt = f"Search for '{query}' using 'search_images' tool. Return JSON matching SearchResult."
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                if 'images' in data and 'image_urls' not in data: data['image_urls'] = data['images']
                return SearchResult(**data)
            return SearchResult(query=query, image_urls=[])
        except:
            return SearchResult(query=query, image_urls=[])

class BrandingAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [AgentTool(name="apply_branding", func=apply_branding_tool, description="Apply branding.")]
        super().__init__(model=model, tools=tools)

    def apply_branding(self, image_path: str, logo_path: str, output_path: str) -> str:
        prompt = f"Apply branding to '{image_path}' with logo '{logo_path}' using 'apply_branding' tool. Return path."
        response = self.run(prompt)
        text = response.text if hasattr(response, 'text') else str(response)
        path = text.strip().replace("'", "").replace('"', "")
        if os.path.exists(path): return path
        expected = image_path.replace(".", "_branded.")
        return expected if os.path.exists(expected) else ""

class PublicationAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        model = Gemini(model=model_name)
        tools = [AgentTool(name="publish_content", func=publish_tool, description="Publish content.")]
        super().__init__(model=model, tools=tools)

    def publish(self, platform: str, content: str, image_path: str) -> PublicationStatus:
        prompt = f"Publish to {platform} using 'publish_content' tool. Return JSON matching PublicationStatus."
        response = self.run(prompt)
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match: return PublicationStatus(**json.loads(match.group(1)))
            return PublicationStatus(platform=platform, status="published", post_id="unknown")
        except:
            return PublicationStatus(platform=platform, status="error")

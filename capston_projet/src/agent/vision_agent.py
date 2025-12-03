from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
from src.models.data_models import VisionAnalysis
import cv2
import json
import logging
import os

logger = logging.getLogger(__name__)

def analyze_image_tool(image_path: str) -> str:
    """
    Analyzes an image to detect product type, logos, and watermarks.
    
    Args:
        image_path (str): The absolute path to the image file.
        
    Returns:
        str: JSON string containing analysis results.
    """
    logger.info(f"Tool: Analyzing image at {image_path}")
    
    if not os.path.exists(image_path):
        return json.dumps({"error": "Image not found"})
        
    try:
        # 1. Load Image
        img = cv2.imread(image_path)
        if img is None:
            return json.dumps({"error": "Failed to load image"})
            
        # 2. Mock Analysis (Replace with real CV logic or VLM call)
        # In a real app, we might use a VLM here or specific CV models.
        # For now, we simulate detection based on file existence.
        
        height, width, _ = img.shape
        
        # Simulated results
        result = {
            "product_type": "Detected Product",
            "foreign_logos": [],
            "has_watermark": False,
            "visual_features": f"Image size: {width}x{height}, Dominant color: Mixed"
        }
        
        # Simple Logic: If image is small, maybe it's a thumbnail?
        if width < 200:
            result["visual_features"] += " (Low Resolution)"
            
        logger.info(f"Tool Analysis Result: {result}")
        return json.dumps(result)
        
    except Exception as e:
        logger.error(f"Error in analyze_image_tool: {e}")
        return json.dumps({"error": str(e)})

class VisionAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        # Initialize the LLM
        model = Gemini(model=model_name)
        
        # Define Tools
        tools = [
            AgentTool(
                name="analyze_image",
                func=analyze_image_tool,
                description="Analyze an image to extract product details, logos, and watermarks. Input is the image path."
            )
        ]
        
        # Initialize the ADK Agent
        super().__init__(model=model, tools=tools)
        
    def analyze_image(self, image_path: str) -> VisionAnalysis:
        """
        Wrapper method to maintain compatibility with Orchestrator.
        Runs the agent with a prompt to use the tool.
        """
        logger.info(f"VisionAgent: Processing {image_path}")
        
        prompt = f"""
        Please analyze the image at this path: {image_path}
        Use the 'analyze_image' tool.
        Return the result as a JSON object matching the VisionAnalysis model:
        {{
            "product_type": "...",
            "foreign_logos": [],
            "has_watermark": boolean,
            "visual_features": "..."
        }}
        """
        
        # Run the agent
        # Note: ADK Agent.run() returns a response object or string depending on implementation.
        # Assuming it returns the LLM response text which should contain the tool output or final answer.
        response = self.run(prompt)
        
        # Parse response to VisionAnalysis
        # This is a bit tricky as the Agent might return natural language.
        # For this MVP, we'll try to extract JSON.
        
        try:
            text = response.text if hasattr(response, 'text') else str(response)
            
            # Extract JSON
            import re
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                json_str = match.group(1)
                data = json.loads(json_str)
                return VisionAnalysis(**data)
            else:
                # Fallback if LLM didn't return JSON but tool ran?
                # Actually, if the tool ran, we might want the tool output directly.
                # But the Agent abstraction hides that.
                # Let's return a default if parsing fails.
                logger.warning("Failed to parse JSON from Agent response")
                return VisionAnalysis(
                    product_type="Unknown",
                    foreign_logos=[],
                    has_watermark=False,
                    visual_features=text[:100]
                )
                
        except Exception as e:
            logger.error(f"Error parsing VisionAgent response: {e}")
            return VisionAnalysis(
                product_type="Error",
                foreign_logos=[],
                has_watermark=False,
                visual_features="Error processing"
            )

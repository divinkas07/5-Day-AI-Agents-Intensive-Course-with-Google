from google.adk.agents.llm_agent import Agent
from google.adk.models.google_llm import Gemini
import json

class CopywritingAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        # Instructions for the agent
        instruction = """
        You are an expert Marketing Copywriter AI.
        Your goal is to take a product description and a tone, and generate optimized content for 3 platforms:
        1. Facebook: Long text, engaging, with a Call to Action (CTA).
        2. Instagram: Short, visual, catchy, with relevant hashtags.
        3. WhatsApp Business: Direct, conversational, focused on conversion.

        You must return the result strictly as a JSON object with the following keys:
        {
            "facebook": "...",
            "instagram": "...",
            "whatsapp": "..."
        }
        Do not add any markdown formatting (like ```json) around the output. Just the raw JSON string.
        """
        
        # Initialize the model
        model = Gemini(model=model_name)
        
        super().__init__(
            model=model,
            name="CopyWriter",
            description="Generates marketing copy for FB, Insta, and WA.",
            instruction=instruction
        )

    def generate_campaign(self, description: str, tone: str) -> dict:
        """
        Generates the marketing campaign content.
        """
        prompt = f"""
        Product Description: {description}
        Desired Tone: {tone}
        
        Generate the 3 posts now.
        """
        
        response = self.run(prompt)
        
        # Parse the response
        try:
            # Handle case where response might be an object or string
            text_response = response.text if hasattr(response, 'text') else str(response)
            
            # Clean up potential markdown code blocks
            text_response = text_response.replace("```json", "").replace("```", "").strip()
            
            return json.loads(text_response)
        except Exception as e:
            return {
                "error": f"Failed to parse agent response: {str(e)}",
                "raw_response": str(response)
            }

def generate_content(description: str, tone: str) -> dict:
    """
    Standalone function to generate content using the CopywritingAgent.
    """
    agent = CopywritingAgent()
    return agent.generate_campaign(description, tone)

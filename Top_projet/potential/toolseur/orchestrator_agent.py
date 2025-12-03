from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
import json
import logging

# Import other agents
from agents.copywriting_agent import CopywritingAgent
from agents.vision_agent import VisionAgent
from agents.search_agent import SearchAgent
from agents.branding_agent import BrandingAgent
from agents.publication_agent import PublicationAgent

logger = logging.getLogger(__name__)

# --- Tool Definitions ---

def analyze_image_tool(image_path: str) -> str:
    """Calls Vision Agent to analyze an image."""
    try:
        agent = VisionAgent()
        result = agent.analyze_image(image_path)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

def generate_copy_tool(description: str, tone: str) -> str:
    """Calls Copywriting Agent to generate text."""
    try:
        agent = CopywritingAgent()
        result = agent.generate_campaign(description, tone)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

def find_image_tool(description: str) -> str:
    """Calls Search Agent to find an image."""
    try:
        agent = SearchAgent()
        result = agent.find_image(description)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

def brand_image_tool(image_path: str, platform: str) -> str:
    """Calls Branding Agent to process an image."""
    try:
        agent = BrandingAgent()
        result = agent.process_image(image_path, platform)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

def publish_content_tool(platform: str, text: str, image_path: str) -> str:
    """Calls Publication Agent to publish content."""
    try:
        agent = PublicationAgent()
        result = agent.publish(platform, text, image_path)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

# --- Orchestrator Agent ---

class OrchestratorAgent(Agent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        instruction = """
        You are the Chief Marketing Orchestrator (Agent Chef).
        Your goal is to help the user manage their marketing campaign by coordinating specialized agents.
        
        You have access to the following tools:
        1. `analyze_image(image_path)`: To understand a product photo provided by the user.
        2. `find_image(description)`: To find a product image on the web if the user doesn't have one.
        3. `generate_copy(description, tone)`: To write marketing text.
        4. `brand_image(image_path, platform)`: To apply the company logo and resize the image.
        5. `publish_content(platform, text, image_path)`: To publish the final post.
        
        **Workflow Guidelines:**
        - Always start by understanding what the user wants.
        - If they provide an image path (or you know it from context), analyze it first.
        - If they need an image, search for it.
        - Once you have product details, generate the copy.
        - Then brand the image for the target platform.
        - Finally, ask for confirmation before publishing (or publish if explicitly told).
        
        Be helpful, professional, and guide the user step-by-step.
        """
        
        model = Gemini(model=model_name)
        
        tools = [
            analyze_image_tool,
            generate_copy_tool,
            find_image_tool,
            brand_image_tool,
            publish_content_tool
        ]
        
        super().__init__(
            model=model,
            name="Mukokai",
            description="Coordinates marketing tasks.",
            instruction=instruction,
            tools=tools
        )

    def chat(self, user_input: str, history: list = None) -> str:
        """
        Processes user input in a chat context.
        """
        from utils.logging_plugin import AgentLoggingPlugin
        plugin = AgentLoggingPlugin("OrchestratorAgent")
        
        # Simple history management for prompt context
        context = ""
        if history:
            for msg in history[-5:]: # Last 5 messages
                role = msg["role"]
                content = msg["content"]
                context += f"{role}: {content}\n"
        
        prompt = f"""
        Conversation History:
        {context}
        
        User: {user_input}
        
        Reply as the Orchestrator.
        """
        
        plugin.log_run_start(user_input)
        try:
            response = self.run(prompt)
            text_response = response.text if hasattr(response, 'text') else str(response)
            plugin.log_run_end(text_response)
            return text_response
        except Exception as e:
            plugin.log_error(str(e))
            raise e

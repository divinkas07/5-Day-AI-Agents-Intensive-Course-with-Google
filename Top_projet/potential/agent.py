from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.models.google_llm import Gemini
import team

class AgentTools(AgentTool):
    def __init__(self, vision_agent, search_agent, publication_agent, copywriting_agent, branding_agent):
        self.vision_agent = vision_agent
        self.search_agent = search_agent
        self.publication_agent = publication_agent
        self.copywriting_agent = copywriting_agent
        self.branding_agent = branding_agent

    def analyze_image(self, image_path: str) -> str:
        """To understand a product photo provided by the user."""
        return self.vision_agent.run(f"Analyze this image: {image_path}").text

    def find_image(self, description: str) -> str:
        """To find a product image on the web if the user doesn't have one."""
        return self.search_agent.run(f"Find an image for: {description}").text

    def generate_copy(self, description: str, tone: str) -> str:
        """To write marketing text."""
        return self.copywriting_agent.run(f"Generate copy for: {description}. Tone: {tone}").text

    def brand_image(self, image_path: str, platform: str) -> str:
        """To apply the company logo and resize the image."""
        return self.branding_agent.run(f"Apply branding to {image_path} for {platform}").text

    def publish_content(self, platform: str, text: str, image_path: str) -> str:
        """To publish the final post."""
        return self.publication_agent.run(f"Publish to {platform}. Text: {text}. Image: {image_path}").text

vision_agent = team.VisionAgent
search_agent = team.SearchAgent
publication_agent = team.PublicationAgent
copywriting_agent = team.CopywritingAgent
branding_agent = team.BrandingAgent

root_agent = Agent(
    model='gemini-2.5-flash',
    name='potential',
    description='Coordinates marketing tasks.',
    instruction="""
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
        """,
    tools=[AgentTools(vision_agent, search_agent, publication_agent, copywriting_agent, branding_agent)]
)
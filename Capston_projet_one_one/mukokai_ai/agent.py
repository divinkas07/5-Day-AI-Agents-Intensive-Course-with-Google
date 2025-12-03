from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.google_search_tool import google_search
from google.adk.models.google_llm import Gemini
from google.genai import types
from typing import List
import logging
from google.adk.plugins.logging_plugin import (LoggingPlugin)
import asyncio
from google.adk.runners import InMemoryRunner
from google.adk.sessions import DatabaseSessionService


import json
import logging

import sys
import os



logging.basicConfig(
    filename='logger.log',
    level=logging.DEBUG,
    format='%(filename)s - %(lineno) - %(levelname)s - %(message)s'
)


# Ensure we can import from the same directory
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Import other agents
from agents import (
    CopywritingAgent,
    VisionAgent,
    SearchAgent,
    BrandingAgent,
    PublicationAgent
)

logger = logging.getLogger(__name__)

# --- Instantiate Sub-Agents ---
# We instantiate them once so they maintain state if needed and to follow ADK patterns.
visionary = VisionAgent()
copywriter = CopywritingAgent()
searcher = SearchAgent()
brander = BrandingAgent()
publisher = PublicationAgent()



# Configure logging
logging.basicConfig(
    filename='../logger.log',
    level=logging.DEBUG,
    format='%(filename)s - %(lineno) - %(levelname)s - %(message)s'
)



logging.debug("Logging initialized successfully")

# retry option
retry_config = types.HttpRetryOptions(
    attempts= 5,
    exp_base= 7,
    initial_delay=1,
    http_status_codes=[403,500,503,504]
)


# --- Main Agent (Mukokai) ---
root_agent = Agent(
        name = "Mukokai",
        model = Gemini(model = 'gemini-2.5-flash-lite', retry_config = retry_config),
        description=" Coordinates marketing tasks. ",


        instruction = """          You are Mukokai, the Chief Marketing Orchestrator.
        Your goal is to help the user manage their marketing campaign by coordinating specialized agents.
        
        You have access to the following tools (sub-agents):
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
        
        Be helpful, professional, and guide the user step-by-step.  """,
        tools = [
            AgentTool( 
            visionary.analyze_image,
            copywriter.generate_campaign,
            searcher.find_image,
            brander.process_image,
            publisher.publish,
            google_search
            )]

)
logging.debug("root_agent initialized")

db_url = "sqlite:///Mukokai_agent_data.db"
session = DatabaseSessionService(db_url = db_url)


runner = InMemoryRunner(
        agent= root_agent,
        plugins=[LoggingPlugin()],
        #session_service = session
)

from tqdm import tqdm
tqdm()
from google.adk.agents import LlmAgent
from google.genai import types
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.runners import InMemoryRunner
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams, StreamableHTTPServerParams
from mcp import StdioServerParameters
import os
from google.adk.apps.app import App, ResumabilityConfig
from google.adk.tools.function_tool import FunctionTool
from google.adk.agents.llm_agent import Agent
from IPython.display import display,Image as IPImage
import base64
print("framework imported")


retry_config = types.HttpRetryOptions(
attempts=5,
exp_base=7,
initial_delay=1,
http_status_codes=[439,500,503,504])

BRIGHT_API_TOKEN = os.getenv("BRIGHT_API_TOKEN")

if True :
    mcp_image_server = McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="npx",  # Run MCP server via npx
                args=[
                        "-y",  # Argument for npx to auto-confirm install
                        "@modelcontextprotocol/server-everything",
                    ],
                    tool_filter = ["getTinyImage", ],
                ),
                timeout=30,
            )
        )
    
# server mcp de kaggle
    kaggle_server = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command='npx',
            args=[
                '-y',
                'mcp-remote',
                'https://www.kaggle.com/mcp'
            ],
        ), timeout = 30
        ))


    time = McpToolset( 
    connection_params= StdioConnectionParams(
        server_params= StdioServerParameters (
            command = 'python',
            args =["-m","mcp_server_time","--local-timezone=America/New_York"]
            )))

"""
    bright_data = McpToolset(
        connection_params=StdioConnectionParams(
            server_params= StdioServerParameters(
                command = "npx",
                args =[
                    "@brightdata/mcp"
                    ],
                env = {'API_TOKEN':BRIGHT_API_TOKEN,
                        'PRO_MODE':'True'}
                ),
                timeout = 30))
"""



#### agent ###

root_agent = Agent(
    model=Gemini(model ='gemini-2.5-flash-lite', Retry_option = retry_config ),
    name='Byll_image_gen',
    # description='Tu es agent IA intelligent qui aide les utilisateurs à répondre a leur question et generer des image en utilisant les outils Mcp.',
    instruction='"Use the MCP Tool to generate images for user queries',
    tools = [mcp_image_server, kaggle_server,time]
    )


runner = InMemoryRunner(agent = root_agent)
print("Runner created successfully")
print("*************agent******start************")


### image decoder

#response = await runner.run_debug("Provide a sample tiny image", verbose=True)

""" 
for event in tqdm(response):
    if event.content and event.content.parts:
        for part in event.content.parts:
            if hasattr(part, "fonction_response") and part.function_response:
                for item in part.function_response.response.get("content",[]):
                    if item.get("type") == "image":
                        display(IPImage(data=base64.b64decode(itme["data"])))"""

    
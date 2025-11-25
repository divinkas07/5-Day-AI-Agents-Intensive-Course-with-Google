from tqdm import tqdm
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


## plans create tool for 
# 1. image generation tool : 
# 2. call the tool in the agent 
# 3. we implant the LRO for many image generation
# 4. image printer


# MCP image generation 

# server pour image generation
image_server = McpToolset (
    connection_params = StreamableHTTPServerParams{
        "url": "https://api.githubcopilot.com/mcp/"
        "header":""
    }  
)

Retry_configuration = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay= 1

)





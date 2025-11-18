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

### MCP

mcp_server = McpToolset(
   connection_params = StdioConnectionParams(
        server_params = StdioServerParameters(
            command = "npx",
            args = [
                "-y",
                "@modelcontextprotocol/server-everything"
            ]
        ),
        timeout=30
    )
)

#configuration http_trey
retry_config = types.HttpRetryOptions(
attempts= 5,
exp_base=7,
initial_delay= 1,
http_status_codes=[429,500,503,503]
)

## LRD fonctionality implamantion

LARGE_ORDER_THERSHOLD = 5 

def place_order_shipping_order( num_containers: int, destination: str, tool_context: ToolContext
) -> dict:
    """Places a shipping order. Requires approval if ordering more than 5 containers (LARGE_ORDER_THRESHOLD).

    Args:
        num_containers: Number of containers to ship
        destination: Shipping destination

    Returns:
        Dictionary with order status
    """
    # -------------------------------------------------------------------
    #--------------------------------------------------------------------
    # if order is great than 5 tools not_called
    if num_containers <= LARGE_ORDER_THERSHOLD:
        return{
            "Statis": "aprouved",
            "order_id": f"ORD-{num_containers}-AUTO",
            "num_containers": num_containers,
            "destination":destination,
            "message": f"order auto-aprouved: {num_containers} container to {destination}"
        }
# if order is Unless than 5 tools called
    if not tool_context.tool_confirmation:
        tool_context.request_confirmation(
            hint = f'large order: {num_containers} containers to {destination}. do you want to approve?',
            payload = {"num_Containers": num_containers, "destination": destination},
        )
        return {  
            "statust": "pending",
            "messege": f"Order for{num_containers} containers require aproval"
        }

    if tool_context.tool_confirmation.confirmed:
        return{
            "status": "aprouved",
            "order_id": f"ORD-{num_containers}-HUMAIN",
            "num_containers": num_containers,
            "destination": destination,
            "message": f"Order aprouved:{num_containers} num_containers to {destination} "
        }
    
    print("long_runngi function created !!!")

    
    # confirmation par l'humain 


root_agent = LlmAgent(
    model= Gemini(model = 'gemini-2.5-flash', Retry_options = retry_config),
    name='nova',
    #description='A helpful assistant for user questions.',
    instruction= """ "You are a shipping coordinator assistant
   When users request to ship containers:
   1. Use the place_shipping_order tool with the number of containers and destination
   2. If the order status is 'pending', inform the user that approval is required
   3. After receiving the final result, provide a clear summary including:
      - Order status (approved/rejected)
      - Order ID (if available)
      - Number of containers and destination
   4. Keep responses concise but informative """,
    tools =[mcp_server,FunctionTool(func = place_order_shipping_order)]
)

"""
for the next part we will start by to create the principal fonction for to builde the agent one step after one !!


"""



    # generate the unique session id
    

    await session_service.create_session(
        app_name = "place_order_shipping_order",
    )
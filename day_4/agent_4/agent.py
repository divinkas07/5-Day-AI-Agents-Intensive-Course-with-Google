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

def count_paper(papers: List[str]):
        """
        this function consist to count number of papers in a list of string
        Args:
        papers : A list of string, where each string is a reseach paper
        return:
        the number of papers iun the list.
        """
        logging.debug(f"count_paper called with {len(papers)} papers")
        count = len(papers)
        logging.debug(f"count_paper returned count: {count}")
        return count


# seacher agent
google_search_agent = Agent(
        name = "google_seacher",
        model = Gemini(model = 'gemini-2.5-flash-lite', retry_config = retry_config),
        description=" Searches information using google_seach ",
        instruction = """ use google seach to find information on the given topic. Return raw search results if the user ask for a list of paper, then give them the list of reseach paper found and ont the summary """,
        tools = [google_search]

)
logging.debug("google_search_agent initialized")

root_agent = Agent(
    model = Gemini(model = 'gemini-2.5-flash', retry_config = retry_config),
    name='Reseacher_agent',
    description='you assist user to seach information with googleseach.',
    instruction=""" your task is to found the reseach paper and to count them
                    you must always to to follow these steps :
                    1) find the reseach paper on the on the user provided topic using the 'google_search_agent'.
                    2) then, pass the papers to 'count_paper' tool to count the number of papers returned
                    3)Return Both the list of reseach papers and the total number of papers=
                """,
    tools = [AgentTool(agent = google_search_agent ), count_paper]
)
logging.debug("root_agent (Reseacher_agent) initialized")

db_url = "sqlite:///agent_4_data.db"
session = DatabaseSessionService(db_url = db_url)


runner = InMemoryRunner(
        agent= root_agent,
        plugins=[LoggingPlugin()],
        #session_service = session
)

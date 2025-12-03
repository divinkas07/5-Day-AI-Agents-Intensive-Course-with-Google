from typing import Any, Dict

from google.adk.agents import Agent, LlmAgent
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.models.google_llm import Gemini
from google.adk.sessions import DatabaseSessionService
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.adk.tools.tool_context import ToolContext
from google.genai import types
print("✅ ADK components imported successfully.")

# stape 2 the presdporessing of the system

async def run_session(
        runner : Runner,
        user_queries:list[list] | str = None, 
        session_name: str = 'default'
):
    print(f"\n ## Session: {session_name} ##\n")
    
    # get the app_name from runner
    app_name = runner.app_name

    #attempt to create the session or to retrieve an existing one

    try:
        session = await session_service.create_session(
            app_name=app_name, user_id= USER_ID, session_id=session_name
        )
    except:
        session = await session_service.get_session(
            app_name = app_name, user_id=USER_ID, session_id=session_name
        )
    
    #query prosess if provid
    if user_queries:
        #convert the simple query ti list for uniform processsing
        if type(user_queries) == str:
            user_queries = [user_queries]

        #precess each query in the list sequqtunaly
        for query in user_queries:
            print(f'User >  {query}')

            #convert the query string to ADK content format
            query = types.Content(role="user",parts= [types.Part(text=query)] ) 
        
            # Stream the responce of agent asynchronly
            async for event in runner.run_async(
                user_id = USER_id, session_id = session_id, new_message= query
            ):
            # chec if event contains valid content
                if event.content and event.content.parts:
                # Filter out empaty or "None" response before printing           
                    if (event.content.cotent.part[0].text == 'None'and event.content.parts[0].text):
                        print(f'{MODEL_NAME} > ', event.content.parts[0].text)
    else:
        print('No queries')

    print("helper fonction Created")


# Retry fonction
retry_option = types.HttpRetryOptions(
    attempts = 5, 
    exp_base = 7,
    initial_delay= 1,
    http_status_codes=[429,500,503,504]
)


# Agent state
APP_NAME = "default"
USER_ID = "default"
SESSION = "default"
MODEL_NAME = "gemini-2.5-flash"

#a agent definition
root_agent = LlmAgent(
    model ='gemini-2.5-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
)


app_compactor = App(
    name = 'app_compactor', root_agent = root_agent, 
    events_compaction_config= EventsCompactionConfig(
        compaction_interval=3,
        overlap_size=1
    )
) 


#point 1 we build with InMEmmory_service information stoked in the RAM
db_url = "sqlite:///my_agent_data.db" #local_sqlite_file
session_service = DatabaseSessionService(db_url=db_url)

# We create the runner or Executor
app_compactor = Runner(agent=root_agent, app_name = APP_NAME, session_service=session_service )


print("session service initialised")
print(f" application {APP_NAME} ")
print(f"user: {USER_ID}" )
print(f"using the session service {session_service.__class__.__name__}")


# compaction function after 5 conversation

# step one create the app 

app_compactor = App(
    name = 'app_compactor', root_agent = root_agent, 
    events_compaction_config= EventsCompactionConfig(
        compaction_interval=3,
        overlap_size=1
    )
) 


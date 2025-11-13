import os
import dotenv
dotenv.load_dotenv()
import time

# Récupère la clé depuis les variables d'environnement (ou .env)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    print("API retrouvée dans l'environnement")
else:
    raise EnvironmentError("GOOGLE_API_KEY introuvable. Ajoutez-la dans votre .env ou variables d'environnement")


from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_search
from google.genai import types
print("framework imported")

def async_chat():
    pass

retry_config=types.HttpRetryOptions(
attempts = 5, # temp maximum d'une requette
exp_base= 7, # delai entre chaque tentative
initial_delay=10, # delai initial avent la premiere tentative
http_status_codes=[429,500, 503, 504] # code d'erreur a prendre en compte pour le retry
)


root_agent = Agent (
    name = "byll_assistant",
    
    model = Gemini(
        model="gemini-2.5-flash",
        retry_options= retry_config
        ),
        description = "simple agent qui repond au question qui lui est posee !!! ",
        instruction = "tu es un agent qui aide les gents evec de recherche sur google pour repondre a leur question tout en donnant le referance de tes recherche",
        tools = [google_search]) 

print("root_agent defini avec succe!")


start = InMemoryRunner(agent=root_agent)
print("demmareur de l'agent bien cree")
print("*****************agent connecter vous pouvait poser vos question directement***********************")



    

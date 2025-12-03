from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Marketing Automation Agents API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Marketing Automation Agents API is running"}

from agents import copywriting, vision, search, branding, publication

app.include_router(copywriting.router, prefix="/copywriting", tags=["Copywriting"])
app.include_router(vision.router, prefix="/vision", tags=["Vision"])
app.include_router(search.router, prefix="/search", tags=["Search"])
app.include_router(branding.router, prefix="/branding", tags=["Branding"])
app.include_router(publication.router, prefix="/publication", tags=["Publication"])

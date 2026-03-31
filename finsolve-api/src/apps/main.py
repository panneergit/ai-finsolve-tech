from src.apps.config import settings
from src.apps.business_service import rag_search
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.apps.schema import BriefRequest, BriefResponse
app = FastAPI(title=settings.project_name, version=settings.project_version)

origins = [
    "http://localhost:3000",  # Next.js frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # or ["*"] for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/', summary="Health Check", description="This is the endpoint check the health of the server")
def get_health_check() -> dict:
    return { "status": "ok" }

@app.post("/brief",
          response_model=BriefResponse,
          summary="Chat message with LLM",
          description="This is the endpoint to search query for LLM with RAG Knowledge")
async def generate_brief(request: BriefRequest) -> BriefResponse:
    brief, source = rag_search(
        thread_id=request.thread_id,
        query=request.query,
        role=request.role,
    )
    return BriefResponse(brief=brief, source=source)
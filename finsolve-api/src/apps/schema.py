from pydantic import BaseModel

class BriefRequest(BaseModel):
    thread_id: str
    role: str
    query: str

class BriefResponse(BaseModel):
    brief: str
    source: str

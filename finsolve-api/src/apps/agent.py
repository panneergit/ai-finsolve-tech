import os
from typing import Any

from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from src.apps.qdrant_service import retrieve, retrieve_by_condition
from src.apps.config import settings

SYSTEM_PROMPT = """You are a helpful HR/Finance/Engineering/Marketing assistant.
Answer the user's question using ONLY the context provided below.
If the context does not contain enough information, say so — do not make things up.
Always cite the section name when referencing specific information."""

# Get property value from .env and set into environment
os.environ["GROQ_API_KEY"] = settings.groq_api_key
os.environ["GROQ_MODEL"] = settings.groq_model

# Define chat groq object
llm = ChatGroq(
    model=os.environ['GROQ_MODEL'],
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2,
)

# Create the agent with InMemory Server
agent = create_agent(
    model=llm,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=InMemorySaver(),
)

def rag(
    thread_id: str,
    query: str,
    collections: list,
    roles: list,
    is_executive: bool,
    top_k: int = 5
) -> tuple[Any, str]:
    """ Get the response from the LLM Model """
    # Retrieve chunks (single-line conditional)
    retrieved_chunks = (
        retrieve(query, top_k)
        if is_executive
        else retrieve_by_condition(query, collections, roles, top_k)
    )

    # Build context
    context = build_context(retrieved_chunks)

    # User query and context information
    user_input_config: dict = {
        "messages": [{
            "role": "user",
            "content": f"Context:\n{context}\nQuestion: {query}"
        }]
    }

    # User config
    user_config: dict = {"configurable": {"thread_id": thread_id}}

    # Prepare request
    response = agent.invoke(
        user_input_config,
        user_config
    )

    # Safe extraction
    # return response.get("messages", [{}])[-1].get("content", "")
    return response["messages"][-1].content, context

def build_context(retrieved_chunks: list[dict]) -> str:
    parts = []
    for i, chunk_val in enumerate(retrieved_chunks, 1):
        parts.append(f"[Source {i}]\n{chunk_val['content']}")
        print(f"[Score: {chunk_val['score']}]\n{chunk_val['content']}")
    return "\n---\n".join(parts)

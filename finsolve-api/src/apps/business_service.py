from typing import Any

from src.apps.agent import rag

def rag_search(thread_id: str, query: str, role: str) -> tuple[Any, str]:
    """ Rag search based on the user inputs """
    # Role configuration
    role_config = {
        "c_level": {
            "is_executive": True,
            "collections": [],
            "roles": []
        },
        "employee": {
            "collections": ["general"],
            "roles": ["c_level", "employee", "engineering", "finance", "marketing"]
        },
        "engineering": {
            "collections": ["general", "engineering"],
            "roles": ["c_level", "engineering"]
        },
        "finance": {
            "collections": ["general", "finance"],
            "roles": ["c_level", "finance"]
        },
        "marketing": {
            "collections": ["general", "marketing"],
            "roles": ["c_level", "marketing"]
        }
    }

    # Default role configuration
    default_config = {
        "collections": ["general"],
        "roles": ["c_level", "employee", "engineering", "finance", "marketing"]
    }

    config = role_config.get(role, default_config)

    is_executive = config.get("is_executive", False)
    collections = config["collections"]
    roles = config["roles"]

    if role not in role_config:
        print("Role not matched, considering default role as employee")

    search_content, context = rag(
        thread_id=thread_id,
        query=query,
        collections=collections,
        roles=roles,
        is_executive=is_executive,
        top_k=3
    )

    print(f"Username: {thread_id} | Search Content: {search_content}")
    return search_content, context

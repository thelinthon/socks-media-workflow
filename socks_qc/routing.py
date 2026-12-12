"""Optional LLM routing via injected client; only task labels leave local runtime."""
import json
from .agent import TOOLS
def route(text, client=None):
    if not isinstance(text,str) or len(text)>2000:
        raise ValueError("invalid request")
    if client is None:
        return {"status":"needs_input","choices":list(TOOLS)}
    response=client(text,tuple(TOOLS))
    data=json.loads(response)
    if not isinstance(data,dict) or set(data)!={"task"} or data["task"] not in TOOLS:
        raise ValueError("invalid route")
    return {"status":"needs_confirmation","task":data["task"]}

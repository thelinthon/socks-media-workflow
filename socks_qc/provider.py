"""Explicit opt-in OpenAI routing; never sends uploaded files."""
import os,json,urllib.request
from .routing import route
def suggest(text,consent=False):
    if consent is not True: return {"status":"needs_confirmation"}
    key=os.environ.get("OPENAI_API_KEY")
    model=os.environ.get("SOCKS_OPENAI_MODEL")
    if not key or not model: return {"status":"needs_input","questions":["Configure OPENAI_API_KEY and SOCKS_OPENAI_MODEL locally"]}
    def client(request,choices):
        body={"model":model,"messages":[{"role":"system","content":"Return JSON with only task, one of "+", ".join(choices)},{"role":"user","content":request}],"response_format":{"type":"json_object"}}
        req=urllib.request.Request("https://api.openai.com/v1/chat/completions",data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=30) as response:
            return json.load(response)["choices"][0]["message"]["content"]
    return route(text,client)

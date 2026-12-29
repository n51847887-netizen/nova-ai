
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq

app = FastAPI(title="GLP CHAT API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://n51847887-netizen.github.io"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None


class ChatRequest(BaseModel):
    messages: list[dict]


@app.get("/")
def home():
    return {"status": "online", "name": "GLP CHAT API"}


@app.post("/api/chat")
def chat(request: ChatRequest):
    if client is None:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is missing")

    messages = []
    for item in request.messages[-20:]:
        role = item.get("role")
        content = item.get("content")

        if role not in ("user", "assistant"):
            continue
        if not isinstance(content, str) or not content.strip():
            continue

        messages.append({
            "role": role,
            "content": content[:4000]
        })

    if not messages or messages[-1]["role"] != "user":
        raise HTTPException(status_code=400, detail="A user message is required")

    try:
        result = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
            max_tokens=1500
        )
        return {"reply": result.choices[0].message.content or ""}
    except Exception:
        raise HTTPException(status_code=502, detail="Groq API request failed")


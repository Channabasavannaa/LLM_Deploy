"""
Medical QA API

Flow of a request:
    user -> /chat -> NeMo Guardrails (input rails) -> vLLM model -> (output rails) -> user
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from nemoguardrails import LLMRails, RailsConfig


# ---------- Load guardrails (reads everything inside the config/ folder) ----------
print("Loading guardrails config...")
config = RailsConfig.from_path("./config")
rails = LLMRails(config)
print("Guardrails loaded!")

app = FastAPI(title="Medical QA API")

# how many old messages we send along with the new question
MAX_HISTORY = 6


# ---------- Request / response formats ----------
class Message(BaseModel):
    role: str       # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[Message] = []


class ChatResponse(BaseModel):
    answer: str


# ---------- Endpoints ----------
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # build the conversation: last few old messages + the new question
    messages = [msg.model_dump() for msg in request.history[-MAX_HISTORY:]]
    messages.append({"role": "user", "content": request.message})

    try:
        result = await rails.generate_async(messages=messages)
    except Exception as error:
        print("Error while generating answer:", error)
        raise HTTPException(status_code=500, detail="Could not generate an answer, please try again")

    return ChatResponse(answer=result["content"])

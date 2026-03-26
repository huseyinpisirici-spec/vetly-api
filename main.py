import httpx
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
import os

app = FastAPI()

# Groq Anahtarını güvenli bir yerden alacağız
GROQ_API_KEY = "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"
URL = "https://api.groq.com/openai/v1/chat/completions"

sessions: Dict[str, List[Dict]] = {}

VETLY_ULTRA_BRAIN = """
Sen Vetly asistanısın. Voiceflow'daki 38 sayfalık mantığı uygula:
1. ADIM ADIM REHBERLİK: Kullanıcı yaş bilgisini verdiyse bir daha sorma.
2. AŞILAMA: 2 aylık için parazit/karma-1; 3 aylık için karma-2/lösemi öner.
3. KISA CEVAP: Profesyonel ve net ol.
"""

class ChatRequest(BaseModel):
    message: str
    user_id: str

@app.get("/")
async def root():
    return {"status": "Vetly API is Running"}

@app.post("/chat")
async def chat(request: ChatRequest):
    u_id = request.user_id
    msg = request.message.strip()

    if u_id not in sessions:
        sessions[u_id] = [{"role": "system", "content": VETLY_ULTRA_BRAIN}]

    sessions[u_id].append({"role": "user", "content": msg})
    
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": sessions[u_id],
        "temperature": 0.3
    }
    
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(URL, json=payload, headers=headers, timeout=30.0)
            if response.status_code == 200:
                reply = response.json()['choices'][0]['message']['content']
                sessions[u_id].append({"role": "assistant", "content": reply})
                return {"reply": reply}
    except Exception as e:
        return {"reply": f"Hata: {str(e)}"}

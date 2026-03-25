from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from gpt4all import GPT4All
import os
import uvicorn
import io
from typing import Optional
from utils.utils import decode_base64

# ─── Configurações do Modelo ─────────────────────────────────────────────────
MODEL_NAME = "DeepSeek-R1-Distill-Llama-8B-Q4_0.gguf"
MODEL_PATH = "./models"

app = FastAPI(title="DeepSeek-R1 API", description="API para interação com o modelo DeepSeek-R1")

# ─── Inicialização do Modelo ────────────────────────────────────────────────
# Carrega o modelo globalmente para ser reutilizado entre as requisições
os.makedirs(MODEL_PATH, exist_ok=True)
print(f"⏳ Carregando modelo {MODEL_NAME}...")
try:
    model = GPT4All(MODEL_NAME, model_path=MODEL_PATH, allow_download=True)
    print("✅ Modelo carregado com sucesso!")
except Exception as e:
    print(f"❌ Erro crítico ao carregar o modelo: {e}")
    raise e

# ─── Modelos de Dados ───────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    prompt: str
    file: Optional[str] = None

class ChatResponse(BaseModel):
    response: str

# ─── Rotas ──────────────────────────────────────────────────────────────────
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Rota para enviar um prompt ao modelo e receber a resposta gerada.
    """
    try:
        file_content = None
        if request.file:
            try:
                file_content = decode_base64(request.file)

            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Erro ao decodificar arquivo base64: {str(e)}")

        with model.chat_session():
            prompt = request.prompt
            if file_content and isinstance(file_content, str):
                prompt = f"Conteúdo do arquivo enviado:\n---\n{file_content}\n---\n\n{prompt}\n---\n\nResponda em portugues do brasil"
            
            full_response = ""
            for token in model.generate(
                prompt,
                max_tokens=2048, 
                temp=0.6, 
                streaming=True
            ):
                full_response += token
            
            return ChatResponse(response=full_response)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar resposta: {str(e)}")

@app.get("/health")
async def health():
    """
    Verifica se a API e o modelo estão operacionais.
    """
    return {"status": "ok", "model": MODEL_NAME}

if __name__ == "__main__":
    # Inicia o servidor uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

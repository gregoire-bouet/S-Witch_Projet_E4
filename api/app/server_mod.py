from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import json

load_dotenv()

# Importe directement ta fonction
import sys
import os

# Ajoute le dossier racine au chemin
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Importe depuis chain_v5_mod
from api.app.chains.chain_final import invoke as chain_v5_invoke, ChatRequest

app = FastAPI(
    title="S-Witch API Server",
    version="0.1.0",
    description="S-Witch Network Configuration Assistant",
)

# Configuration CORS pour permettre au frontend d'appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "S-Witch API is running", "status": "ready"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/chat")
async def chat(request: dict):
    """
    Endpoint principal pour le frontend HTML
    """
    try:
        print(f"Requete recue: {request.get('question', '')}")
        print(f"Historique: {len(request.get('chat_history', []))} echanges")
        
        # Prepare les donnees
        chat_request = ChatRequest(
            chat_history=request.get('chat_history', []),
            topology=request.get('topology', '{}'),
            question=request.get('question', '')
        )
        
        # Appelle ta fonction
        results = await chain_v5_invoke(chat_request)
        
        print(f"Resultats generes pour {len(results)} equipements")
        return results
        
    except Exception as e:
        print(f"Erreur: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e), "results": []}

@app.post("/v5/invoke")
async def invoke_v5(request: dict):
    """
    Endpoint version 5 pour compatibilite
    """
    try:
        chat_request = ChatRequest(
            chat_history=request.get('chat_history', []),
            topology=request.get('topology', '{}'),
            question=request.get('question', '')
        )
        results = await chain_v5_invoke(chat_request)
        return {"output": results}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("Serveur S-Witch demarre !")
    print("API disponible sur: http://localhost:8000")
    print("Endpoint principal: POST http://localhost:8000/chat")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
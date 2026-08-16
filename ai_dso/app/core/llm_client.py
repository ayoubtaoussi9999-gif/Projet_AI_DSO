# app/core/llm_client.py
"""Client Ollama partagé pour toute l'application."""
import openai
from config import Config

client = openai.OpenAI(
    base_url=Config.OLLAMA_URL,
    api_key=Config.LLM_API_KEY,   # Requis par le SDK, non vérifié par Ollama
)


def verifier_ollama() -> bool:
    """Vérifie qu'Ollama est démarré et que le modèle est disponible."""
    try:
        modeles = client.models.list()
        noms    = [m.id for m in modeles.data]
        if not any(Config.MODELE in n for n in noms):
            print(f"Modèle '{Config.MODELE}' non trouvé.")
            print(f"   Lance : ollama pull {Config.MODELE}")
            return False
        print(f"Ollama OK - modèle '{Config.MODELE}' disponible")
        return True
    except Exception as e:
        print(f"Ollama non joignable : {e}")
        print("   Lance : ollama serve")
        return False

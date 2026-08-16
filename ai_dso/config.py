# ai_dso/config.py
import os

class Config:

    # Base de données
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./ai_dso.db"
    )

    # Mode LLM
    LLM_MODE       = os.getenv("LLM_MODE", "ollama")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL   = os.getenv("OPENAI_MODEL",   "gpt-4o")

    # Ollama (local)
    # si la vitesse prime sur la précision.
    OLLAMA_URL  = os.getenv("OLLAMA_URL",  "http://localhost:11434/v1")
    MODELE      = os.getenv("MODELE",      "mistral")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "ollama")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))

    # Fichier catalogue CMS (export "Rapport 1")
    # et F3 (suggestion de Service ID CMS).
    PROGRAMMES_EXCEL = os.getenv(
        "PROGRAMMES_EXCEL", "../CMS_.xlsx"
    )
    COL_SERVICE_ID         = "Service Id"
    COL_NOM_SERVICE        = "Nom du service"
    COL_NOM_SERVICE_CLIENT = "Nom du service Client"
    COL_ORIGINE            = "Origine"
    COL_DESTINATION        = "Destination"
    COL_NOM_PROGRAMME      = "Nom du programme"
    COL_PROGRAMME_ID       = "Programme Id"
    COL_STATUT             = "Statut du service"

# ai_dso_v2/config.py
import os

class Config:

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///../referentiel-ot/data.db"
    )

    OLLAMA_URL  = os.getenv("OLLAMA_URL",  "http://localhost:11434/v1")
    MODELE      = os.getenv("MODELE",      "mistral")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "ollama")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))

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

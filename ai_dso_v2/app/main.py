# app/main.py
from pathlib import Path

from flask import Flask

from app.routes import bp
from app.core.llm_client import verifier_ollama

STATIC_DIR = Path(__file__).resolve().parent / "static"


def _version_fichier(nom_fichier: str) -> str:
    """Horodatage du fichier statique, en cache-busting (?v=...)."""
    chemin = STATIC_DIR / nom_fichier
    return str(int(chemin.stat().st_mtime)) if chemin.exists() else "0"


def creer_app() -> Flask:
    application = Flask(__name__)
    application.register_blueprint(bp)
    application.jinja_env.globals["css_version"] = _version_fichier("style.css")

    with application.app_context():
        verifier_ollama()

    return application


app = creer_app()

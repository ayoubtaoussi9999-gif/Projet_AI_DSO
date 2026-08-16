# app/main.py
from contextlib              import asynccontextmanager
from pathlib                 import Path
from fastapi                 import FastAPI, Request
from fastapi.staticfiles     import StaticFiles
from fastapi.templating      import Jinja2Templates
from fastapi.responses       import HTMLResponse
from app.routers             import dso as dso_router
from app.core.llm_client     import verifier_ollama


@asynccontextmanager
async def lifespan(app: FastAPI):
    verifier_ollama()
    yield

app = FastAPI(title="AI DSO - Globecast", lifespan=lifespan)

STATIC_DIR    = Path(__file__).resolve().parent / "static"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

templates = Jinja2Templates(directory=TEMPLATES_DIR)


def _version_fichier(nom_fichier: str) -> str:
    """Horodatage de dernière modification d'un fichier statique, utilisé en cache-busting (?v=."""
    chemin = STATIC_DIR / nom_fichier
    return str(int(chemin.stat().st_mtime)) if chemin.exists() else "0"


templates.env.globals["css_version"] = _version_fichier("style.css")

@app.get("/", response_class=HTMLResponse)
@app.get("/web/classify", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse(
        request,
        "classify.html",
        {}
    )

app.include_router(
    dso_router.router,
    prefix="/api/dso",
    tags=["DSO Classification"],
)

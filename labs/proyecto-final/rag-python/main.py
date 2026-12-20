from pathlib import Path
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).parent.parent.parent
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

app = FastAPI(
    title="Motor RAG - CodeLens AI",
    description="Servicio de búsqueda semántica para documentación de repositorios",
    version="1.0.0"
)

# Modelos
class ContextRequest(BaseModel):
    pr_id: str
    query: Optional[str] = None

class ContextResponse(BaseModel):
    pr_id: str
    context: List[str]
    relevant_docs: List[str]

# Variables de entorno
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "local-key")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "auto")

@app.get("/")
async def root():
    return {"message": "Motor RAG - CodeLens AI"}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "rag-python"}

@app.post("/api/revisar-pr/{pr_id}/contexto", response_model=ContextResponse)
async def obtener_contexto(pr_id: str, request: ContextRequest):
    """
    Obtener contexto relevante para la revisión de un PR
    """
    try:
        # Aquí iría la lógica de búsqueda semántica
        # Por ahora, devolvemos un contexto de ejemplo
        context = [
            "guias/arquitectura/REST.md",
            "patrones/Singleton",
            "estandares/codigo/Java.md"
        ]
        
        relevant_docs = [
            "Documentación de arquitectura REST",
            "Patrones de diseño comunes",
            "Estándares de código Java"
        ]
        
        return ContextResponse(
            pr_id=pr_id,
            context=context,
            relevant_docs=relevant_docs
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener contexto: {str(e)}")

@app.post("/api/revisar-pr/{pr_id}/indexar")
async def indexar_documento(pr_id: str, file_path: str):
    """
    Indexar un documento en la base de datos vectorial
    """
    try:
        # Aquí iría la lógica de indexación
        return {"message": f"Documento {file_path} indexado para PR {pr_id}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al indexar documento: {str(e)}")

@app.get("/api/revisar-pr/{pr_id}/documentos")
async def obtener_documentos(pr_id: str):
    """
    Obtener documentos indexados para un PR
    """
    try:
        # Aquí iría la lógica de recuperación de documentos
        return {
            "pr_id": pr_id,
            "documentos": [
                "guias/arquitectura/REST.md",
                "patrones/Singleton",
                "estandares/codigo/Java.md"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener documentos: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
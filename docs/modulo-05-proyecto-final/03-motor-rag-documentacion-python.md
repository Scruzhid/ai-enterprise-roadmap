# 5.3 Motor RAG Python: Indexación y Búsqueda Semántica

**Duración estimada:** 30 minutos

## Objetivos
- Implementar el servicio RAG en `labs/proyecto-final/rag-python/`
- Indexar documentación del repositorio
- Implementar búsqueda semántica con embeddings
- Configurar FastAPI y Pydantic
- Crear endpoints REST para contexto

## Teoría Directa

### ¿Qué es RAG?

**RAG (Retrieval-Augmented Generation)** es una técnica que:
1. Busca documentos relevantes en una base de datos vectorial
2. Los pasa al LLM como contexto
3. El LLM genera una respuesta basada en ese contexto

**Analogía con Java:**
- RAG es como un `HashMap<String, Documento>` que busca documentos por semántica
- En lugar de `get("clave")`, usamos embeddings para buscar por significado

### Embeddings

**Embeddings** son representaciones numéricas de texto:
- Cada palabra/frase se convierte en un vector de números
- Palabras similares tienen vectores cercanos
- Se usan para búsqueda semántica

**Analogía con Java:**
- Embeddings son como `double[]` o `List<Double>` que representan el significado de un texto

### FastAPI y Pydantic

**FastAPI** es un framework web moderno para Python:
- Tipado fuerte
- Documentación automática de APIs
- Async/await nativo

**Pydantic** es una librería para validación de datos:
- Define clases con tipos
- Valida automáticamente los datos entrantes
- Genera JSON automáticamente

**Analogía con Java:**
- FastAPI es como Spring Boot
- Pydantic es como Lombok + Bean Validation

## Ejercicio Práctico

### Paso 1: Crear Estructura del Proyecto

```bash
mkdir -p labs/proyecto-final/rag-python/src/{api,core,models}
mkdir -p labs/proyecto-final/rag-python/data
mkdir -p labs/proyecto-final/rag-python/tests
```

### Paso 2: Crear archivo requirements.txt

`labs/proyecto-final/rag-python/requirements.txt`:
```txt
fastapi==0.115.0
uvicorn==0.32.0
pydantic==2.9.2
openai==1.54.0
chromadb==0.6.3
python-dotenv==1.0.1
httpx==0.27.2
```

### Paso 3: Crear configuración

`labs/proyecto-final/rag-python/src/core/config.py`:
```python
# src/core/config.py
"""
Configuración del sistema RAG.
Define URLs, modelos y parámetros de configuración.
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Configuración del sistema RAG"""

    # Configuración de la API de OpenAI (usada para embeddings)
    openai_api_key: str = "local-key"
    openai_base_url: str = "http://localhost:31415/v1"
    openai_model: str = "auto"

    # Configuración de la base de datos vectorial
    chroma_db_path: str = "./data/chroma_db"
    collection_name: str = "codelens_docs"

    # Configuración del servidor
    host: str = "0.0.0.0"
    port: int = 8000

    # Configuración del backend Java
    backend_url: str = "http://localhost:8081"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```

### Paso 4: Crear modelos Pydantic

`labs/proyecto-final/rag-python/src/models/documento.py`:
```python
# src/models/documento.py
"""
Modelos Pydantic para documentos.
Definen la estructura de los documentos que se indexan.
"""

from pydantic import BaseModel, Field
from typing import Optional

class Documento(BaseModel):
    """Documento a indexar"""
    id: str = Field(..., description="ID único del documento")
    contenido: str = Field(..., description="Contenido del documento")
    metadata: dict = Field(default_factory=dict, description="Metadatos del documento")

class DocumentoBusqueda(BaseModel):
    """Documento de búsqueda"""
    texto: str = Field(..., description="Texto a buscar")
    top_k: int = Field(default=3, description="Número de resultados a devolver")

class ContextoDTO(BaseModel):
    """DTO para contexto devuelto al backend Java"""
    documentos: list[str] = Field(..., description="Documentos relevantes")
    resumen: str = Field(..., description="Resumen de los documentos")

class RespuestaBusqueda(BaseModel):
    """Respuesta de búsqueda"""
    resultados: list[dict] = Field(..., description="Resultados de búsqueda")
    total: int = Field(..., description="Total de resultados")
```

### Paso 5: Crear servicio de embeddings

`labs/proyecto-final/rag-python/src/core/embeddings.py`:
```python
# src/core/embeddings.py
"""
Servicio para generar embeddings.
Convierte texto en vectores numéricos.
"""

from openai import OpenAI
from typing import List
import numpy as np

class ServicioEmbeddings:
    """Servicio para generar embeddings"""

    def __init__(self, api_key: str, base_url: str, model: str):
        """
        Inicializa el servicio de embeddings.

        Args:
            api_key: API key de OpenAI
            base_url: URL base de la API
            model: Modelo de embeddings a usar
        """
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model

    def generar_embedding(self, texto: str) -> List[float]:
        """
        Genera un embedding para un texto.

        Args:
            texto: Texto a convertir en embedding

        Returns:
            Lista de floats que representa el embedding
        """
        response = self.client.embeddings.create(
            input=texto,
            model=self.model
        )
        return response.data[0].embedding

    def generar_embeddings_batch(self, textos: List[str]) -> List[List[float]]:
        """
        Genera embeddings para múltiples textos.

        Args:
            textos: Lista de textos

        Returns:
            Lista de embeddings
        """
        embeddings = []
        for texto in textos:
            embedding = self.generar_embedding(texto)
            embeddings.append(embedding)
        return embeddings

    def calcular_similitud_coseno(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calcula la similitud de coseno entre dos vectores.

        Args:
            vec1: Primer vector
            vec2: Segundo vector

        Returns:
            Similitud de coseno (0 a 1)
        """
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)
```

### Paso 6: Crear servicio de base de datos vectorial

`labs/proyecto-final/rag-python/src/core/vector_db.py`:
```python
# src/core/vector_db.py
"""
Servicio para interactuar con la base de datos vectorial.
Usa ChromaDB para almacenar y buscar embeddings.
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any
import uuid

class ServicioVectorDB:
    """Servicio para interactuar con ChromaDB"""

    def __init__(self, persist_directory: str, collection_name: str):
        """
        Inicializa la base de datos vectorial.

        Args:
            persist_directory: Directorio donde se guarda ChromaDB
            collection_name: Nombre de la colección
        """
        # Crear cliente de ChromaDB
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False
            )
        )

        # Obtener o crear colección
        self.collection = self.client.get_or_create_collection(
            name=collection_name
        )

    def agregar_documento(self, contenido: str, metadata: Dict[str, Any] = None) -> str:
        """
        Agrega un documento a la base de datos.

        Args:
            contenido: Contenido del documento
            metadata: Metadatos del documento

        Returns:
            ID del documento agregado
        """
        doc_id = str(uuid.uuid4())

        # Generar embedding
        from src.core.embeddings import ServicioEmbeddings
        embeddings_service = ServicioEmbeddings(
            api_key="local-key",
            base_url="http://localhost:31415/v1",
            model="auto"
        )
        embedding = embeddings_service.generar_embedding(contenido)

        # Agregar a ChromaDB
        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[contenido],
            metadatas=[metadata or {}]
        )

        return doc_id

    def buscar(self, texto_busqueda: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Busca documentos similares a un texto.

        Args:
            texto_busqueda: Texto a buscar
            top_k: Número de resultados a devolver

        Returns:
            Lista de documentos similares
        """
        from src.core.embeddings import ServicioEmbeddings

        # Generar embedding del texto de búsqueda
        embeddings_service = ServicioEmbeddings(
            api_key="local-key",
            base_url="http://localhost:31415/v1",
            model="auto"
        )
        embedding_busqueda = embeddings_service.generar_embedding(texto_busqueda)

        # Buscar en ChromaDB
        results = self.collection.query(
            query_embeddings=[embedding_busqueda],
            n_results=top_k
        )

        # Formatear resultados
        documentos = []
        for i in range(len(results['documents'][0])):
            documentos.append({
                'id': results['ids'][0][i],
                'contenido': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distancia': results['distances'][0][i]
            })

        return documentos

    def obtener_todos(self) -> List[Dict[str, Any]]:
        """
        Obtiene todos los documentos de la colección.

        Returns:
            Lista de todos los documentos
        """
        results = self.collection.get()

        documentos = []
        for i in range(len(results['ids'])):
            documentos.append({
                'id': results['ids'][i],
                'contenido': results['documents'][i],
                'metadata': results['metadatas'][i]
            })

        return documentos
```

### Paso 7: Crear servicio de contexto

`labs/proyecto-final/rag-python/src/core/contexto.py`:
```python
# src/core/contexto.py
"""
Servicio para generar contexto para el LLM.
Combina búsqueda semántica con resumen.
"""

from typing import List, Dict, Any
from src.core.vector_db import ServicioVectorDB

class ServicioContexto:
    """Servicio para generar contexto para el LLM"""

    def __init__(self, vector_db: ServicioVectorDB):
        """
        Inicializa el servicio de contexto.

        Args:
            vector_db: Servicio de base de datos vectorial
        """
        self.vector_db = vector_db

    def generar_contexto(self, texto_busqueda: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Genera contexto para el LLM.

        Args:
            texto_busqueda: Texto de búsqueda
            top_k: Número de documentos a incluir

        Returns:
            Diccionario con contexto y resumen
        """
        # Buscar documentos relevantes
        resultados = self.vector_db.buscar(texto_busqueda, top_k)

        # Extraer contenidos
        contenidos = [r['contenido'] for r in resultados]

        # Generar resumen
        resumen = self._generar_resumen(contenidos)

        return {
            'documentos': contenidos,
            'resumen': resumen
        }

    def _generar_resumen(self, contenidos: List[str]) -> str:
        """
        Genera un resumen de los documentos.

        Args:
            contenidos: Lista de contenidos

        Returns:
            Resumen de los contenidos
        """
        if not contenidos:
            return "No se encontraron documentos relevantes."

        # En producción, usar un LLM para generar el resumen
        # Aquí es una simplificación
        resumen = "Documentos relevantes encontrados:\n\n"
        for i, contenido in enumerate(contenidos, 1):
            resumen += f"{i}. {contenido[:200]}...\n"

        return resumen
```

### Paso 8: Crear API con FastAPI

`labs/proyecto-final/rag-python/src/api/main.py`:
```python
# src/api/main.py
"""
API principal de RAG.
Define los endpoints REST para el sistema.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.core.vector_db import ServicioVectorDB
from src.core.contexto import ServicioContexto
from src.models.documento import Documento, DocumentoBusqueda, ContextoDTO, RespuestaBusqueda
from src.core.config import settings

# Crear aplicación FastAPI
app = FastAPI(
    title="CodeLens RAG Engine",
    description="Motor de búsqueda semántica para CodeLens AI",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar servicios
vector_db = ServicioVectorDB(
    persist_directory=settings.chroma_db_path,
    collection_name=settings.collection_name
)
contexto_service = ServicioContexto(vector_db)

@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "CodeLens RAG Engine está funcionando",
        "version": "1.0.0"
    }

@app.get("/health")
async def health():
    """Endpoint de salud"""
    return {"status": "healthy"}

@app.post("/api/revisar-pr/{prId}/contexto")
async def obtener_contexto(prId: str, busqueda: DocumentoBusqueda) -> ContextoDTO:
    """
    Obtiene contexto para un PR específico.

    Args:
        prId: ID del PR
        busqueda: Texto de búsqueda

    Returns:
        Contexto con documentos relevantes
    """
    try:
        contexto = contexto_service.generar_contexto(
            texto_busqueda=busqueda.texto,
            top_k=busqueda.top_k
        )

        return ContextoDTO(
            documentos=contexto['documentos'],
            resumen=contexto['resumen']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/revisar-pr/{prId}/indexar")
async def indexar_documento(prId: str, documento: Documento) -> str:
    """
    Indexa un documento en la base de datos.

    Args:
        prId: ID del PR
        documento: Documento a indexar

    Returns:
        ID del documento indexado
    """
    try:
        doc_id = vector_db.agregar_documento(
            contenido=documento.contenido,
            metadata={
                'prId': prId,
                **documento.metadata
            }
        )
        return doc_id
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/revisar-pr/{prId}/documentos")
async def obtener_documentos(prId: str) -> List[Dict[str, Any]]:
    """
    Obtiene todos los documentos indexados para un PR.

    Args:
        prId: ID del PR

    Returns:
        Lista de documentos
    """
    try:
        documentos = vector_db.obtener_todos()
        # Filtrar por PR
        documentos_filtrados = [
            d for d in documentos
            if d['metadata'].get('prId') == prId
        ]
        return documentos_filtrados
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Paso 9: Crear archivo main.py

`labs/proyecto-final/rag-python/main.py`:
```python
# main.py
"""
Punto de entrada de la aplicación RAG.
"""

from src.api.main import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
```

### Paso 10: Ejecutar y Probar

```bash
cd labs/proyecto-final/rag-python

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar la aplicación
python main.py

# Probar el endpoint
curl -X POST http://localhost:8000/api/revisar-pr/123/contexto \
  -H "Content-Type: application/json" \
  -d '{"texto": "patrón de diseño singleton", "top_k": 3}'
```

## Recursos de Apoyo

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [OpenAI Embeddings API](https://platform.openai.com/docs/guides/embeddings)
- [ChromaDB Documentation](https://docs.trychroma.com/)

## Checklist de Cierre
- [ ] He creado la estructura del proyecto Python
- [ ] He configurado FastAPI y Pydantic
- [ ] He implementado el servicio de embeddings
- [ ] He configurado ChromaDB
- [ ] He creado los endpoints REST
- [ ] He ejecutado la aplicación con python main.py
- [ ] He probado el endpoint con curl

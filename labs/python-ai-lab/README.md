# Laboratorio Python - AI Enterprise Roadmap

Entorno virtual y scripts modulares para los laboratorios de Python.

## Estructura

- `requirements.txt`: Dependencias del proyecto
- `01_ping_freellmapi.py`: Prueba de conexión a FreeLLMAPI (OpenAI compatible)
- `02_embeddings_demo.py`: Demostración de embeddings con ChromaDB
- `03_rag_simple.py`: Ejemplo básico de RAG (Retrieval-Augmented Generation)

## Setup

### 1. Crear entorno virtual
```bash
cd labs/python-ai-lab
python3 -m venv .venv
```

### 2. Activar entorno virtual (macOS)
```bash
source .venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

## Configuración

El código lee las variables de entorno desde `.env` en la raíz del proyecto:
- `OPENAI_BASE_URL`: URL del endpoint OpenAI compatible (por defecto: `http://localhost:31415/v1`)
- `OPENAI_API_KEY`: API key (por defecto: `local-key`)
- `OPENAI_MODEL`: Nombre del modelo (por defecto: `auto`)

## Ejecutar scripts

```bash
# Activar entorno primero
source .venv/bin/activate

# Ejecutar prueba de conexión
python 01_ping_freellmapi.py

# Ejecutar demo de embeddings
python 02_embeddings_demo.py

# Ejecutar ejemplo RAG
python 03_rag_simple.py
```

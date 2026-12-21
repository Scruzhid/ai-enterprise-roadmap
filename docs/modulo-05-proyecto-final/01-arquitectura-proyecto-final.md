# 5.1 Arquitectura del Proyecto Final: CodeLens AI

**Duración estimada:** 30 minutos

## Objetivos
- Diseñar la arquitectura de CodeLens AI (Copiloto Técnico de Revisión de Pull Requests)
- Entender la comunicación entre microservicios Java y Python
- Configurar FreeLLMAPI como motor LLM local
- Definir los roles de cada componente en el sistema

## Teoría Directa

### ¿Qué es CodeLens AI?

**CodeLens AI** es un sistema que:
1. Recibe un Pull Request (PR) de un repositorio
2. Analiza el código con un LLM para identificar riesgos técnicos
3. Genera una revisión técnica estructurada
4. Busca en la documentación del repositorio para dar contexto
5. Proporciona recomendaciones de mejora

### Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                     Repositorio Git                          │
│  (GitHub/GitLab con PRs)                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Webhook (PR abierto)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Backend Java (Spring Boot + Spring AI)              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 1. ChatClient - Orquestador principal                 │  │
│  │ 2. Validación estructurada de riesgos                 │  │
│  │ 3. Métricas de código (complexity, duplicación)       │  │
│  │ 4. Integración con FreeLLMAPI (http://localhost:31415) │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (POST /api/revisar-pr)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Motor RAG Python (FastAPI + Pydantic)               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 1. Indexación de documentación del repositorio        │  │
│  │ 2. Búsqueda semántica (Embeddings)                     │  │
│  │ 3. Recuperación de contexto relevante                 │  │
│  │ 4. Generación de contexto para el LLM                 │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (GET /api/revisar-pr/{prId}/contexto)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              FreeLLMAPI (Motor LLM Local)                    │
│  http://localhost:31415/v1                                    │
│  Modelo: auto                                               │
└─────────────────────────────────────────────────────────────┘
```

### Componentes del Sistema

#### 1. Backend Java (Orquestador)

**Propósito:** Recibir el PR, coordinar la revisión y generar el reporte final.

**Tecnologías:**
- Spring Boot 3.5+
- Spring AI (ChatClient)
- Structured Outputs (para validación de riesgos)
- OpenFeign (para comunicación con Python)

**Responsabilidades:**
- Recibir PR via webhook
- Extraer código del PR
- Llamar al motor RAG para obtener contexto
- Enviar todo al LLM para generar revisión
- Devolver reporte estructurado

#### 2. Motor RAG Python (Contexto)

**Propósito:** Buscar en la documentación del repositorio para dar contexto al revisor.

**Tecnologías:**
- FastAPI
- Pydantic (DTOs)
- OpenAI Embeddings API (o modelo local)
- ChromaDB o FAISS (vector database)

**Responsabilidades:**
- Indexar guías de arquitectura
- Indexar estándares de equipo
- Indexar patrones de código
- Buscar documentos relevantes para el PR

#### 3. FreeLLMAPI (Motor LLM)

**Propósito:** Proveer el modelo LLM para generar la revisión.

**Configuración:**
- Endpoint: `http://localhost:31415/v1`
- Modelo: `auto`
- API Key: `local-key`

### Flujo de Trabajo

```
1. Desarrollador abre PR en GitHub
   ↓
2. Webhook envía evento a Backend Java
   ↓
3. Backend Java extrae código del PR
   ↓
4. Backend Java llama a Motor RAG para obtener contexto
   ↓
5. Motor RAG busca en documentación relevante
   ↓
6. Backend Java envía código + contexto a FreeLLMAPI
   ↓
7. FreeLLMAPI genera revisión técnica
   ↓
8. Backend Java valida estructura de la revisión
   ↓
9. Backend Java devuelve reporte al usuario
```

### Roles del Sistema

| Componente | Rol |
|------------|-----|
| Backend Java | Orquestador, validador, generador de reportes |
| Motor RAG Python | Proveedor de contexto documentado |
| FreeLLMAPI | Motor de generación de texto (LLM) |
| Repositorio Git | Fuente de código y PRs |

## Ejercicio Práctico

### Paso 1: Definir Requisitos del Sistema

Crea un archivo `docs/modulo-05-proyecto-final/requisitos.md`:

```markdown
# Requisitos del Sistema CodeLens AI

## Funcionales
- [ ] Recibir PRs vía webhook
- [ ] Analizar código con LLM
- [ ] Buscar contexto en documentación
- [ ] Generar revisión técnica estructurada
- [ ] Devolver reporte JSON con riesgos y recomendaciones

## No Funcionales
- [ ] Latencia < 5 segundos para revisión
- [ ] Soporte para Java, Python, JavaScript
- [ ] Integración con GitHub/GitLab
- [ ] Configuración vía application.yml
```

### Paso 2: Definir DTOs del Sistema

Crea `docs/modulo-05-proyecto-final/dtos.md`:

```markdown
# DTOs del Sistema

## PRRequest
```json
{
  "prId": "123",
  "repoUrl": "https://github.com/empresa/repo",
  "branch": "feature/nueva-funcionalidad",
  "files": [
    {
      "path": "src/main/java/com/empresa/Service.java",
      "content": "public class Service { ... }"
    }
  ]
}
```

## PRResponse
```json
{
  "prId": "123",
  "status": "APPROVED|REVIEW_REQUIRED|CHANGES_REQUESTED",
  "risks": [
    {
      "level": "HIGH|MEDIUM|LOW",
      "category": "SECURITY|PERFORMANCE|MAINTAINABILITY",
      "description": "Riesgo detectado",
      "recommendation": "Recomendación sugerida"
    }
  ],
  "metrics": {
    "complexity": 8.5,
    "duplicacion": 0.0,
    "linesOfCode": 150
  },
  "context": [
    "Documento de referencia: guias/arquitectura/REST.md",
    "Patrón usado: Singleton"
  ]
}
```

## RiesgoDTO
```json
{
  "level": "HIGH",
  "category": "SECURITY",
  "description": "Exposición de credenciales en código",
  "recommendation": "Usar variables de entorno para configuración"
}
```
```

### Paso 3: Definir Diagrama de Componentes

Crea `docs/modulo-05-proyecto-final/diagrama-componentes.md`:

```markdown
# Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────┐
│                     Repositorio Git                          │
│  (GitHub/GitLab con PRs)                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Webhook (PR abierto)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Backend Java (Spring Boot + Spring AI)              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 1. WebhookController - Recibe eventos de PR           │  │
│  │ 2. RevisorService - Orquesta la revisión              │  │
│  │ 3. ChatClient - Comunicación con LLM                  │  │
│  │ 4. ValidadorEstructurado - Valida riesgos            │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (POST /api/revisar-pr)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Motor RAG Python (FastAPI + Pydantic)               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 1. Router - Endpoints de búsqueda                    │  │
│  │ 2. Indexador - Carga documentación                   │  │
│  │ 3. Buscador - Búsqueda semántica                     │  │
│  │ 4. ServicioContexto - Genera contexto para LLM       │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (GET /api/revisar-pr/{prId}/contexto)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              FreeLLMAPI (Motor LLM Local)                    │
│  http://localhost:31415/v1                                    │
│  Modelo: auto                                               │
└─────────────────────────────────────────────────────────────┘
```
```

## Recursos de Apoyo

- [Spring AI Documentation](https://docs.spring.io/spring-ai/reference/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAI Embeddings API](https://platform.openai.com/docs/guides/embeddings)

## Checklist de Cierre
- [ ] Entiendo la arquitectura del sistema CodeLens AI
- [ ] He definido los roles de cada componente
- [ ] He creado los DTOs del sistema
- [ ] He dibujado el diagrama de componentes
- [ ] He documentado el flujo de trabajo

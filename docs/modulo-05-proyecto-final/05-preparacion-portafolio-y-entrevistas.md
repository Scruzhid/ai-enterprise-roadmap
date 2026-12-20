# 5.5 Preparación para Portafolio y Entrevistas

**Duración estimada:** 30 minutos

## Objetivos
- Documentar el proyecto en GitHub
- Crear diagramas y capturas profesionales
- Preparar el README del proyecto
- Entender qué explicar en entrevistas técnicas
- Completar el checklist final del curso

## Teoría Directa

### ¿Qué incluir en un portafolio?

Un buen portafolio debe incluir:
1. **Proyecto completo** con código fuente
2. **README profesional** con descripción, stack y instrucciones
3. **Capturas de pantalla** de la aplicación funcionando
4. **Diagramas de arquitectura**
5. **Demo en vivo** (GitHub Pages, Vercel, etc.)
6. **Enlaces a repositorios** y documentación

### ¿Qué explicar en entrevistas?

**Tecnologías:**
- Spring Boot: Framework para aplicaciones Java
- Spring AI: Integración con LLMs
- FastAPI: Framework web para Python
- Pydantic: Validación de datos
- RAG: Retrieval-Augmented Generation
- Embeddings: Representación vectorial de texto

**Conceptos de IA:**
- LLM: Large Language Model
- Prompt Engineering: Diseño de prompts efectivos
- Structured Outputs: Salidas estructuradas del LLM
- Contexto: Información adicional al LLM
- Métricas de código: Análisis de calidad

## Ejercicio Práctico

### Paso 1: Crear README Profesional

`labs/proyecto-final/README.md`:
```markdown
# CodeLens AI - Sistema de Revisión Técnica de Pull Requests con IA

![CodeLens AI](https://img.shields.io/badge/CodeLens_AI-1.0.0-blue)
![Java](https://img.shields.io/badge/Java-21-orange)
![Python](https://img.shields.io/badge/Python-3.12-green)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-3.4-red)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-yellow)

Sistema de revisión técnica de Pull Requests que utiliza LLMs para analizar código, identificar riesgos y generar recomendaciones basadas en la documentación del repositorio.

## 🎯 Características

- ✅ **Análisis de código con LLM**: Revisa código Java, Python y JavaScript
- ✅ **Búsqueda semántica**: Busca en documentación del repositorio
- ✅ **Validación estructurada**: Devuelve riesgos con categorías y niveles
- ✅ **Métricas de código**: Calcula complejidad, duplicación y líneas de código
- ✅ **Integración con GitHub/GitLab**: Webhooks para PRs
- ✅ **Motor LLM local**: FreeLLMAPI para privacidad y costos reducidos

## 🏗️ Arquitectura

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

## 🚀 Stack Tecnológico

### Backend Java
- **Spring Boot 3.4**: Framework web
- **Spring AI 1.0.0-M5**: Integración con LLMs
- **ChatClient**: API fluida para interactuar con LLMs
- **Structured Outputs**: Validación de respuestas del LLM
- **OpenFeign**: Comunicación con Python

### Motor RAG Python
- **FastAPI 0.115.0**: Framework web
- **Pydantic 2.9.2**: Validación de datos
- **OpenAI Embeddings**: Generación de embeddings
- **ChromaDB 0.6.3**: Base de datos vectorial
- **Uvicorn**: Servidor ASGI

### Motor LLM
- **FreeLLMAPI**: Motor LLM local
- **Modelo**: auto
- **Endpoint**: http://localhost:31415/v1

## 📦 Instalación

### Requisitos Previos

- Java 21+
- Python 3.12+
- Maven 3.8+
- FreeLLMAPI corriendo en `http://localhost:31415/v1`

### Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone <repositorio-url>
   cd ai-enterprise-roadmap/labs/proyecto-final
   ```

2. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   # Editar .env según tu configuración
   ```

3. **Iniciar FreeLLMAPI:**
   ```bash
   # Consultar documentación de FreeLLMAPI para instalación
   # Asegurar que está disponible en http://localhost:31415/v1
   ```

## 🚀 Ejecución

### Arranque Unificado

```bash
# Dar permisos de ejecución
chmod +x start.sh stop.sh test-integration.sh test-repo-ejemplo.sh

# Iniciar todas las aplicaciones
./start.sh
```

### Arranque Individual

**Backend Java:**
```bash
cd backend-java
mvn spring-boot:run
```

**Motor RAG Python:**
```bash
cd rag-python
python main.py
```

## 🧪 Pruebas

### Prueba de Integración

```bash
./test-integration.sh
```

### Prueba con Repositorio de Ejemplo

```bash
./test-repo-ejemplo.sh
```

## 📊 Endpoints

### Backend Java

- `GET /api/revisar-pr/health` - Health check
- `POST /api/revisar-pr` - Revisar PR

**Request:**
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

**Response:**
```json
{
  "prId": "123",
  "status": "REVIEW_REQUIRED",
  "risks": [
    {
      "level": "HIGH",
      "category": "SECURITY",
      "description": "Exposición de credenciales en código",
      "recommendation": "Usar variables de entorno para configuración"
    }
  ],
  "metrics": {
    "complexity": 8.5,
    "duplicacion": 0.0,
    "linesOfCode": 150
  },
  "context": [
    "guias/arquitectura/REST.md",
    "patrones/Singleton"
  ]
}
```

### Motor RAG Python

- `GET /` - Raíz
- `GET /health` - Health check
- `POST /api/revisar-pr/{prId}/contexto` - Obtener contexto
- `POST /api/revisar-pr/{prId}/indexar` - Indexar documento
- `GET /api/revisar-pr/{prId}/documentos` - Obtener documentos

## 📚 Documentación

- [Arquitectura](../docs/modulo-05-proyecto-final/01-arquitectura-proyecto-final.md)
- [Backend Java](../docs/modulo-05-proyecto-final/02-backend-orquestador-java.md)
- [Motor RAG Python](../docs/modulo-05-proyecto-final/03-motor-rag-documentacion-python.md)
- [Integración y Pruebas](../docs/modulo-05-proyecto-final/04-integracion-end-to-end-y-pruebas.md)

## 🎓 Aprendizajes

### Tecnologías Aprendidas

- **Spring Boot**: Framework para aplicaciones Java
- **Spring AI**: Integración con LLMs
- **FastAPI**: Framework web para Python
- **Pydantic**: Validación de datos
- **RAG**: Retrieval-Augmented Generation
- **Embeddings**: Representación vectorial de texto
- **ChromaDB**: Base de datos vectorial
- **FreeLLMAPI**: Motor LLM local

### Conceptos de IA

- **LLM**: Large Language Model
- **Prompt Engineering**: Diseño de prompts efectivos
- **Structured Outputs**: Salidas estructuradas del LLM
- **Contexto**: Información adicional al LLM
- **Métricas de código**: Análisis de calidad

## 🤝 Contribuciones

Este proyecto es un ejemplo educativo. Si quieres contribuir:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

MIT

## 👤 Autor

Desarrollador Junior (DAM) con experiencia en Java y Liferay 7.4

## 📧 Contacto

- Email: tu-email@example.com
- LinkedIn: tu-linkedin
- GitHub: tu-github
```

### Paso 2: Crear diagramas de arquitectura

`labs/proyecto-final/diagramas/`:
```bash
mkdir -p labs/proyecto-final/diagramas
```

`labs/proyecto-final/diagramas/arquitectura.md`:
```markdown
# Diagrama de Arquitectura de CodeLens AI

## Diagrama de Componentes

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

## Flujo de Trabajo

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

## Tecnologías

### Backend Java
- Spring Boot 3.4
- Spring AI 1.0.0-M5
- ChatClient
- Structured Outputs
- OpenFeign

### Motor RAG Python
- FastAPI 0.115.0
- Pydantic 2.9.2
- OpenAI Embeddings
- ChromaDB 0.6.3
- Uvicorn

### Motor LLM
- FreeLLMAPI
- Modelo: auto
- Endpoint: http://localhost:31415/v1
```

### Paso 3: Crear capturas de pantalla

`labs/proyecto-final/capturas/`:
```bash
mkdir -p labs/proyecto-final/capturas
```

`labs/proyecto-final/capturas/README.md`:
```markdown
# Capturas de Pantalla

## Ejecución de la Aplicación

![Ejecución](./ejecucion.png)

## Respuesta del Backend Java

![Respuesta Backend](./respuesta_backend.png)

## Respuesta del Motor RAG Python

![Respuesta RAG](./respuesta_rag.png)

## Prueba de Integración

![Prueba Integración](./prueba_integracion.png)
```

### Paso 4: Crear presentación para entrevistas

`labs/proyecto-final/presentacion-interview.md`:
```markdown
# Presentación para Entrevistas - CodeLens AI

## Introducción (1 minuto)

"CodeLens AI es un sistema de revisión técnica de Pull Requests que utiliza LLMs para analizar código, identificar riesgos y generar recomendaciones basadas en la documentación del repositorio."

## Stack Tecnológico (2 minutos)

### Backend Java
- **Spring Boot 3.4**: Framework web para aplicaciones Java
- **Spring AI 1.0.0-M5**: Integración con LLMs
- **ChatClient**: API fluida para interactuar con LLMs
- **Structured Outputs**: Validación de respuestas del LLM
- **OpenFeign**: Comunicación con Python

### Motor RAG Python
- **FastAPI 0.115.0**: Framework web moderno para Python
- **Pydantic 2.9.2**: Validación de datos con tipado fuerte
- **OpenAI Embeddings**: Generación de embeddings para búsqueda semántica
- **ChromaDB 0.6.3**: Base de datos vectorial
- **Uvicorn**: Servidor ASGI

### Motor LLM
- **FreeLLMAPI**: Motor LLM local para privacidad y costos reducidos
- **Modelo**: auto
- **Endpoint**: http://localhost:31415/v1

## Arquitectura (2 minutos)

"El sistema tiene tres componentes principales:

1. **Backend Java**: Orquestador principal que recibe PRs, coordina la revisión y genera reportes
2. **Motor RAG Python**: Servicio que busca en la documentación del repositorio para dar contexto al revisor
3. **FreeLLMAPI**: Motor LLM local que genera la revisión técnica"

## Flujo de Trabajo (2 minutos)

"El flujo de trabajo es:

1. Desarrollador abre PR en GitHub
2. Webhook envía evento a Backend Java
3. Backend Java extrae código del PR
4. Backend Java llama a Motor RAG para obtener contexto
5. Motor RAG busca en documentación relevante
6. Backend Java envía código + contexto a FreeLLMAPI
7. FreeLLMAPI genera revisión técnica
8. Backend Java valida estructura de la revisión
9. Backend Java devuelve reporte al usuario"

## Desafíos Técnicos (2 minutos)

### Desafío 1: Comunicación entre Java y Python
"Usé REST API con Spring Boot y FastAPI. Spring Boot usa RestTemplate para hacer llamadas HTTP a Python, y FastAPI expone endpoints REST para que Java los llame."

### Desafío 2: Validación de respuestas del LLM
"Usé Structured Outputs de Spring AI para definir clases Java que el LLM debe llenar. Esto garantiza que la respuesta siempre tenga el formato esperado."

### Desafío 3: Búsqueda semántica
"Usé embeddings para convertir texto en vectores numéricos. ChromaDB almacena los embeddings y permite buscar documentos similares por significado, no por palabras clave."

### Desafío 4: Manejo de errores
"Implementé manejo de errores en ambos lados. En Java uso try-catch para capturar errores de conexión, timeouts y errores del LLM. En Python uso FastAPI's exception handling."

## Aprendizajes (2 minutos)

### Tecnologías Aprendidas
- Spring Boot: Framework para aplicaciones Java
- Spring AI: Integración con LLMs
- FastAPI: Framework web para Python
- Pydantic: Validación de datos
- RAG: Retrieval-Augmented Generation
- Embeddings: Representación vectorial de texto
- ChromaDB: Base de datos vectorial
- FreeLLMAPI: Motor LLM local

### Conceptos de IA
- LLM: Large Language Model
- Prompt Engineering: Diseño de prompts efectivos
- Structured Outputs: Salidas estructuradas del LLM
- Contexto: Información adicional al LLM
- Métricas de código: Análisis de calidad

## Demo (2 minutos)

"Voy a mostrar cómo funciona el sistema. Primero, inicio las aplicaciones..."

[Demo en vivo]

## Conclusión (1 minuto)

"CodeLens AI es un proyecto que me ha permitido aprender sobre Spring Boot, Spring AI, FastAPI, Pydantic, RAG, embeddings y mucho más. Es un proyecto que puedo explicar en detalle en una entrevista técnica."
```

### Paso 5: Crear checklist final del curso

`labs/proyecto-final/checklist-final.md`:
```markdown
# Checklist Final del Curso

## Módulo 1 - Fundamentos LLM
- [ ] 1.1 Introducción a LLMs - Conceptos básicos y arquitectura
- [ ] 1.2 Tokens y contexto - Comprensión de límites y optimización
- [ ] 1.3 Structured Outputs - Formatos estructurados y validación
- [ ] 1.4 Lab Logs - Práctica con logs y análisis de respuestas
- [ ] 1.5 Harness y Agentes de IA - Arquitectura de ejecución

## Módulo 2 - Spring AI
- [x] 2.0 Guía Rápida de Spring Boot - Explicación desde cero
- [x] 2.1 ChatClient y Prompts - Uso de ChatClient fluido y plantillas parametrizadas
- [x] 2.2 Memoria Conversacional y Advisors - ChatMemory y interceptores
- [x] 2.3 Function Calling en Java - Exponer métodos Java como herramientas
- [x] 2.4 Lab Asistente Portales - Microservicio de soporte para portales

## Módulo 3 - Python desde cero
- [ ] 3.1 Python para Desarrolladores Java - Sintaxis básica, listas, diccionarios y venv
- [ ] 3.2 Clases, Pydantic y JSON - DTOs, validación y manejo de archivos
- [ ] 3.3 Consumo de APIs y Async/Await - Llamadas HTTP y SDK de OpenAI
- [ ] 3.4 Embeddings y RAG Simple - Vectores semánticos y pipelines de recuperación
- [ ] 3.5 Lab Buscador de Documentación - Proyecto integrador con RAG

## Módulo 4 - Agentes Autónomos y MCP
- [ ] 4.1 Arquitectura de Agentes Autónomos - Workflows vs agentes, ReAct, Plan-and-Execute, Reflection
- [ ] 4.2 Tool Calling Avanzado en Java - Herramientas seguras y tipadas con Spring AI @Tool
- [ ] 4.3 Model Context Protocol (MCP) - Arquitectura Cliente-Servidor, Tools, Resources, Prompts
- [ ] 4.4 Seguridad y Guardrails en Agentes - Prompt injection, human-in-the-loop, observabilidad
- [ ] 4.5 Lab Agente Auditor de Código - Mini-proyecto en Java (Spring AI) y Python (MCP)

## Módulo 5 - Proyecto Final
- [x] 5.1 Arquitectura integradora - Diseño del sistema completo
- [x] 5.2 Backend orquestador Java - Implementación paso a paso
- [x] 5.3 Motor RAG documentación Python - Indexación y búsqueda semántica
- [x] 5.4 Integración end-to-end y pruebas - Comunicación REST y pruebas reales
- [x] 5.5 Preparación para portafolio y entrevistas - Documentación y presentación

## Checklist de Portafolio
- [ ] README profesional con descripción, stack e instrucciones
- [ ] Diagramas de arquitectura
- [ ] Capturas de pantalla de la aplicación funcionando
- [ ] Demo en vivo (GitHub Pages, Vercel, etc.)
- [ ] Enlaces a repositorios y documentación
- [ ] Presentación para entrevistas preparada

## Checklist de Entrevistas
- [ ] Entender y explicar la arquitectura del sistema
- [ ] Explicar el flujo de trabajo
- [ ] Explicar los desafíos técnicos y soluciones
- [ ] Explicar las tecnologías aprendidas
- [ ] Explicar los conceptos de IA aplicados
- [ ] Demostrar el proyecto en vivo

## Checklist de Cierre
- [ ] Completar todas las lecciones del curso
- [ ] Ejecutar todos los laboratorios prácticos
- [ ] Verificar que todos los ejemplos funcionan localmente
- [ ] Documentar aprendizajes y dudas
- [ ] Marcar lecciones completadas en README.md
- [ ] Preparar portafolio y presentación para entrevistas
```

### Paso 6: Actualizar LUNA.md

Ahora voy a actualizar LUNA.md con la nueva información.<tool_call>edit_file<arg_key>path</arg_key><arg_value>LUNA.md
# AI Enterprise Roadmap

**Transición rápida hacia Ingeniería de IA aplicada a entornos corporativos**

---

## 🎯 Perfil y Objetivo

- **Perfil base:** Desarrollador Junior (DAM) con experiencia en Java y Liferay 7.4 (portales empresariales)
- **Objetivo:** Transición rápida hacia Ingeniería de IA aplicada a entornos corporativos y desarrollo de sistemas agénticos
- **Metodología:** Micro-lecciones prácticas de máximo 30 minutos cada una, totalmente documentadas y ejecutables en local

## 🛠️ Stack Técnico Obligatorio

- **Core Empresarial:** Java 25 + Spring Boot 3.5+ + Spring AI (compatible con endpoint OpenAI local `http://localhost:31415/v1`)
- **Ecosistema IA / Agentes:** Python 3.12+ + FastAPI + Pydantic + SDK oficial de OpenAI / MCP
- **Motor LLM Local:** FreeLLMAPI en `http://localhost:31415/v1` usando el alias de modelo `auto`

---

## 📚 Temario Detallado (25 micro-lecciones)

### Módulo 1 - Fundamentos LLM (5 lecciones)
- [ ] **1.1** Introducción a LLMs - Conceptos básicos y arquitectura
- [ ] **1.2** Tokens y contexto - Comprensión de límites y optimización
- [ ] **1.3** Structured Outputs - Formatos estructurados y validación
- [ ] **1.4** Lab Logs - Práctica con logs y análisis de respuestas
- [ ] **1.5** Harness y Agentes de IA - Arquitectura de ejecución

### Módulo 2 - Spring AI (5 lecciones)
- [ ] **2.0** Guía Rápida de Spring Boot - Explicación desde cero para desarrolladores Java
- [ ] **2.1** ChatClient y Prompts - Uso de ChatClient fluido y plantillas parametrizadas
- [ ] **2.2** Memoria Conversacional y Advisors - ChatMemory y interceptores
- [ ] **2.3** Function Calling en Java - Exponer métodos Java como herramientas
- [ ] **2.4** Lab Asistente Portales - Microservicio de soporte para portales

### Módulo 3 - Python desde cero (5 lecciones)
- [ ] **3.1** Python para Desarrolladores Java - Sintaxis básica, listas, diccionarios y venv
- [ ] **3.2** Clases, Pydantic y JSON - DTOs, validación y manejo de archivos
- [ ] **3.3** Consumo de APIs y Async/Await - Llamadas HTTP y SDK de OpenAI
- [ ] **3.4** Embeddings y RAG Simple - Vectores semánticos y pipelines de recuperación
- [ ] **3.5** Lab Buscador de Documentación - Proyecto integrador con RAG

### Módulo 4 - Agentes Autónomos y MCP (5 lecciones)
- [ ] **4.1** Arquitectura de Agentes Autónomos - Workflows vs agentes, ReAct, Plan-and-Execute, Reflection
- [ ] **4.2** Tool Calling Avanzado en Java - Herramientas seguras y tipadas con Spring AI @Tool
- [ ] **4.3** Model Context Protocol (MCP) - Arquitectura Cliente-Servidor, Tools, Resources, Prompts
- [ ] **4.4** Seguridad y Guardrails en Agentes - Prompt injection, human-in-the-loop, observabilidad
- [ ] **4.5** Lab Agente Auditor de Código - Mini-proyecto en Java (Spring AI) y Python (MCP)

### Módulo 5 - Proyecto Final (5 lecciones)
- [ ] **5.1** Arquitectura integradora - Diseño del sistema completo
- [ ] **5.2** Backend orquestador Java - Implementación paso a paso
- [ ] **5.3** Motor RAG documentación Python - Indexación y búsqueda semántica
- [ ] **5.4** Integración end-to-end y pruebas - Comunicación REST y pruebas reales
- [ ] **5.5** Preparación para portafolio y entrevistas - Documentación y presentación

---

## 🚀 Instrucciones de Arranque

### Requisitos Previos

1. **Java 25** - JDK 25 o superior
2. **Python 3.12+** - Python 3.12 o superior
3. **FreeLLMAPI** - Motor LLM local en `http://localhost:31415/v1`
4. **Maven 3.8+** - Gestor de dependencias para Java
5. **pip** - Gestor de paquetes para Python

### Configuración Inicial

1. **Clonar el repositorio:**
   ```bash
   git clone <repositorio-url>
   cd ai-enterprise-roadmap
   ```

2. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   # Editar .env y ajustar los valores según tu entorno:
   # - OPENAI_BASE_URL=http://localhost:31415/v1   (Python)
   # - OPENAI_BASE_URL=http://localhost:31415      (Spring AI / Java)
   # - OPENAI_API_KEY=freellmapi-...               (API Key local de FreeLLMAPI)
   # - OPENAI_MODEL=auto
   ```

3. **Iniciar FreeLLMAPI:**
   ```bash
   # Consultar documentación de FreeLLMAPI para instalación
   # Asegurar que el motor LLM local está disponible en http://localhost:31415/v1
   ```

### Estructura del Repositorio

```
ai-enterprise-roadmap/
├── README.md                    # Índice general y progreso
├── COPILOT.md                   # Instrucciones para el agente de IA
├── .env.example                 # Plantilla de variables de entorno
├── .gitignore                   # Archivos a ignorar en git
├── docs/                       # Documentación de lecciones
│   ├── modulo-01-fundamentos/  # Lecciones 1.1-1.5
│   ├── modulo-02-spring-ai/    # Lecciones 2.0-2.4
│   ├── modulo-03-python-desde-cero/  # Lecciones 3.1-3.5
│   ├── modulo-04-agentes-mcp/  # Lecciones 4.1-4.5
│   └── modulo-05-proyecto-final/# Lecciones 5.1-5.5
├── labs/                       # Laboratorios prácticos
│   ├── java-spring-ai/         # Proyecto Maven Java
│   ├── python-ai-lab/          # Entorno Python
│   │   └── modulo03/           # Scripts del Módulo 3
│   └── proyecto-final/         # Proyecto integrador Java + Python
│       ├── backend-java/       # Backend orquestador (Spring Boot)
│       ├── rag-python/         # Motor RAG (FastAPI)
│       ├── diagramas/          # Diagramas de arquitectura
│       ├── capturas/          # Capturas de pantalla
│       └── scripts/           # Scripts de arranque y pruebas
└── .lunacode/                  # Configuración Luna Code
```

### Flujo de Trabajo por Módulo

1. **Leer la lección** en `docs/modulo-X-xxx/`
2. **Crear o actualizar COPILOT.md** con instrucciones específicas para el agente (si aplica)
3. **Ejecutar el laboratorio** correspondiente en `labs/`
4. **Marcar como completado** el checkbox en README.md
5. **Verificar conocimientos** con el checklist de cierre

### Comandos de Ejecución

#### Python (entorno virtual)
```bash
# 1. Crear el entorno virtual
cd labs/python-ai-lab
python3 -m venv .venv

# 2. Activar el entorno virtual (Linux/Mac)
source .venv/bin/activate
# En Windows: .venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar scripts del Módulo 3
python modulo03/01_fundamentos_java_to_python.py
python modulo03/02_pydantic_dto_parser.py
python modulo03/03_cliente_llm_async.py
python modulo03/04_rag_documentacion.py
python modulo03/05_lab_buscador_docs.py
```

#### Java (Maven)
```bash
# 1. Entrar al laboratorio Java
cd labs/java-spring-ai

# 2. Compilar el proyecto
mvn clean compile

# 3. Arrancar la aplicación Spring Boot
mvn spring-boot:run

# 4. Verificar el endpoint de salud (en otra terminal)
curl http://localhost:8080/api/ai/ping
```

---

## 📖 Recursos de Apoyo

- **HolaMundo:** Tutoriales básicos de IA
- **MoureDev:** Cursos avanzados de desarrollo con IA
- **Documentación oficial:** Spring AI, OpenAI Python SDK, FastAPI

---

## ✅ Checklist de Cierre

- [ ] Completar todas las lecciones del módulo actual
- [ ] Ejecutar todos los laboratorios prácticos
- [ ] Verificar que todos los ejemplos funcionan localmente
- [ ] Documentar aprendizajes y dudas
- [ ] Marcar lecciones completadas en README.md
- [ ] Preparar portafolio y presentación para entrevistas

---
*Última actualización: 2025-06-20*
*Versión: 1.0.0*
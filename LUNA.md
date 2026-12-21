# Contexto y Reglas del Proyecto: ai-enterprise-roadmap

## Perfil y Objetivo
- **Perfil base:** Desarrollador Junior (DAM) con experiencia en Java y Liferay 7.4 (portales empresariales).
- **Objetivo:** Transición rápida hacia Ingeniería de IA aplicada a entornos corporativos y desarrollo de sistemas agénticos.
- **Metodología:** Micro-lecciones prácticas de máximo 30 minutos cada una, totalmente documentadas y ejecutables en local.

## Stack Técnico Obligatorio
- **Core Empresarial:** Java 25 + Spring Boot 3.5+ + Spring AI (compatible con endpoint OpenAI local `http://localhost:31415/v1`).
- **Ecosistema IA / Agentes:** Python 3.12+ + FastAPI + Pydantic + SDK oficial de OpenAI / MCP.
- **Motor LLM Local:** FreeLLMAPI en `http://localhost:31415/v1` usando el alias de modelo `auto`.

## Estructura del Repositorio
- `README.md`: Índice general del curso, tabla de progreso con checkboxes `[ ]` y guía rápida.
- `COPILOT.md`: Archivo de reglas para el agente de IA (instrucciones de estilo, prioridades, etc.).
- `docs/modulo-01-fundamentos/`: Lecciones 1.1 a 1.5 (Fundamentos LLM, Tokens, Structured Outputs, Lab Logs y Harness/Agentes).
- `docs/modulo-02-spring-ai/`: Lecciones 2.1 a 2.4 (Java + Spring AI aplicado a entornos empresariales).
- `docs/modulo-03-python-desde-cero/`: Lecciones 3.1 a 3.5 (Python desde cero para desarrolladores Java).
- `docs/modulo-04-agentes-mcp/`: Lecciones 4.1 a 4.5 (Arquitectura de agentes autónomos, Tool Calling avanzado en Java, MCP, Seguridad y guardrails, Lab Agente Auditor de Código).
- `labs/java-spring-ai/src/main/java/com/example/springai/service/AuditorService.java`: Servicio agéntico con @Tool para lectura controlada de archivos y análisis de código.
- `labs/python-ai-lab/modulo04/servidor_mcp_auditor.py`: Servidor MCP con tools, resources y prompts para auditoría de código.
- `labs/python-ai-lab/modulo04/cliente_mcp_auditor.py`: Cliente MCP para probar el servidor de auditoría.
- `docs/modulo-05-proyecto-final/`: Proyecto integrador Java + Python (Asistente documental y auditoría para portales).
- `labs/java-spring-ai/`: Proyecto Maven para los laboratorios de Java.
- `labs/python-ai-lab/`: Entorno virtual y scripts modulares para los laboratorios de Python.

## Reglas Estrictas para el Agente (Luna Code)
1. **Incrementalidad:** Genera archivos de forma incremental (un módulo o lección por turno) para mantener alta calidad y bajo consumo de tokens.
2. **Conexión estándar:** Todo código de ejemplo debe leer `OPENAI_BASE_URL` (por defecto `http://localhost:31415/v1`), `OPENAI_API_KEY` (por defecto `local-key`) y `OPENAI_MODEL` (por defecto `auto`).
3. **Formato de lecciones:** Cada archivo `.md` dentro de `docs/` debe incluir: Duración estimada (≤ 30 min), Objetivos, Teoría directa con ejemplos en Java/Python, Ejercicio práctico paso a paso, Recursos de apoyo opcionales (HolaMundo / MoureDev) y Checklist de cierre.
4. **Archivos de reglas:** Siempre crear o actualizar `COPILOT.md` con instrucciones específicas para el agente (rol, estilo de código, prioridades, reglas de negocio).
5. **Python para Java:** En módulos de Python, siempre incluir analogías con Java (ArrayList vs list, HashMap vs dict, @dataclass vs Record, etc.).
6. **Ejecutabilidad 100%:** Todos los scripts de Python deben incluir al principio:
   - `from pathlib import Path`
   - `from dotenv import load_dotenv`
   - Cargar explícitamente el `.env` de la raíz del proyecto: `load_dotenv(Path(__file__).resolve().parents[2] / '.env')` (ajustando `parents` según la profundidad real de cada script).
   - En todos los bucles de streaming (`for chunk in stream:`), usar siempre la validación segura: `if chunk.choices and chunk.choices[0].delta.content:`
   - En todas las lecciones `.md`, antes de cada bloque de ejercicio práctico, incluir el bloque de terminal exacto para ejecutarlo desde cero (activando `source .venv/bin/activate` en Python o cargando variables del `.env` antes de `mvn spring-boot:run` en Java).
7. **Estándar obligatorio para ejercicios prácticos:** Cada sección de Ejercicio Práctico en los archivos `.md` de `docs/` debe incluir:
   - Paso 1 (Requisitos): verificar servicios activos y archivos de configuración (`.env`).
   - Paso 2 (Python): código completo con `load_dotenv` apuntando al `.env` de la raíz y validación segura `if chunk.choices and chunk.choices[0].delta.content:` en bucles de streaming, más el bloque exacto de terminal para ejecutarlo.
   - Paso 3 (Java): código completo con declaración `package` explícita, más el prompt exacto para generarlo con Luna Code.
   - Paso 4 (Ejecución y pruebas): comandos exactos de arranque y `curl`, más subsección "Resultado esperado" detallando el arranque del servidor y las respuestas esperadas de cada endpoint.
   - Cada paso debe incluir una subsección "Resultado esperado" explicando qué debe imprimirse o mostrarse por consola.

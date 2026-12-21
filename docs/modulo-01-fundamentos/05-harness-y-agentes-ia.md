# 1.5 Harness y Agentes de IA: Arquitectura de Ejecución

**Duración estimada:** 25 minutos

## Objetivos
- Comprender qué es un AI Harness (arnés de ejecución)
- Entender la diferencia entre un chat tradicional y un Agente de IA
- Aprender a usar Harness y Agentes en desarrollo de software real
- Optimizar el flujo de trabajo con Luna Code y FreeLLMAPI

## Teoría Directa

### ¿Qué es un AI Harness?

Un **AI Harness** (o arnés de ejecución) es la capa de infraestructura que rodea al LLM y gestiona toda la complejidad operativa:

```yaml
AI Harness = LLM + Gestión de Contexto + Memoria + Herramientas + Permisos + Reintentos + Validación
```

**Componentes clave:**
- **Gestión de contexto**: Inyección de system prompts, conversaciones previas, documentos externos
- **Memoria**: Persistencia de conversaciones (Redis, base de datos, archivos)
- **Herramientas**: Conexión a APIs, bases de datos, servicios externos
- **Permisos**: Control de acceso y seguridad (RBAC, scopes)
- **Reintentos**: Manejo de errores transitorios (rate limits, timeouts)
- **Validación**: Schema validation (JSON, Pydantic, JSON Schema)

**Por qué importa más que el modelo aislado:**
- Un modelo GPT-4 sin harness es inútil en producción
- El harness proporciona la "inteligencia operativa" que hace que el modelo sea útil
- Permite escalar, monitorizar y mantener sistemas en producción

### ¿Qué es un Agente de IA?

Un **Agente de IA** es un sistema que sigue un bucle de control:

```
Planificar → Actuar → Observar → Planificar → Actuar → ...
```

**Diferencia con un chat tradicional:**
- **Chat tradicional**: Responde a la última pregunta (reactivo)
- **Agente**: Toma decisiones, usa herramientas, recuerda contexto, ejecuta acciones (proactivo)

**Ejemplo de bucle de un Agente:**
1. **Planificar**: El LLM decide qué hacer ("Necesito buscar información en la base de datos")
2. **Actuar**: El harness ejecuta la búsqueda y devuelve resultados
3. **Observar**: El LLM analiza los resultados y decide el siguiente paso
4. **Iterar**: Repite hasta cumplir el objetivo

### Uso en Desarrollo de Software Real

**Casos de uso:**
- **Automatización de CI/CD**: Agentes que detectan errores, generan PRs, ejecutan tests
- **Auditoría de código**: Agentes que analizan commits, detectan vulnerabilidades
- **Generación de documentación**: Agentes que leen código y generan READMEs
- **Debugging**: Agentes que analizan logs y proponen soluciones

**Cómo sacar partido en el IDE (Luna Code):**

1. **División de tareas**: Usa el modo Plan para descomponer problemas grandes
2. **Archivos de reglas**: Crea `COPILOT.md` con instrucciones específicas para el agente
3. **Modo Plan vs Auto**:
   - **Plan**: El agente propone un plan detallado antes de ejecutar
   - **Auto**: El agente ejecuta directamente (más rápido, menos control)
4. **Gestión de contexto**: Incluye archivos relevantes en el prompt
5. **Verificación automatizada**: Usa tests y linters para validar cambios

**Ejemplo de archivo COPILOT.md:**
```markdown
# COPILOT.md - Instrucciones para el Agente de IA

## Rol
Eres un desarrollador Senior Java con experiencia en Spring Boot y Liferay 7.4.

## Estilo de Código
- Usar Java 25 con Spring Boot 3.5+
- Seguir convenciones de código de Google Java Style
- Usar Lombok para reducir boilerplate
- Inyectar dependencias con @Autowired o constructor injection

## Reglas de Negocio
- Validar siempre los datos de entrada con @Valid
- Usar excepciones personalizadas para errores de negocio
- Implementar logging con SLF4J
- Usar DTOs para transferencia de datos

## Prioridades
1. Seguridad (OWASP Top 10)
2. Rendimiento (caching, lazy loading)
3. Mantenibilidad (clean code, DRY)
```

## Ejercicio Práctico

### Paso 1: Requisitos
Verificar que FreeLLMAPI está activo en http://localhost:31415 y que .env existe en la raíz con OPENAI_API_KEY real.

### Paso 2: Python — bucle de agente con herramientas
Incluir el código completo de labs/python-ai-lab/05_harness_agent.py con load_dotenv apuntando al .env de la raíz y la validación segura if chunk.choices and chunk.choices[0].delta.content:.

```bash
# Terminal para ejecutar el script
cd labs/python-ai-lab && source .venv/bin/activate && python 05_harness_agent.py
```

```python
from pathlib import Path
from dotenv import load_dotenv

import os
from openai import OpenAI
import json

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).resolve().parents[2]
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

# Configuración estándar
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "local-key"),
)

def buscar_documentacion(query):
    """Simula una herramienta de búsqueda de documentación."""
    return f"Documentación encontrada para: {query}"

def agente_harness(objetivo):
    """Bucle de agente: Planificar → Actuar → Observar."""
    messages = [
        {"role": "system", "content": "Eres un agente de IA. Usa las herramientas disponibles para cumplir el objetivo."},
        {"role": "user", "content": objetivo}
    ]

    max_iteraciones = 3
    for i in range(max_iteraciones):
        print(f"\n--- Iteración {i + 1} ---")

        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "auto"),
            messages=messages,
            stream=True
        )

        respuesta_completa = ""
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                contenido = chunk.choices[0].delta.content
                respuesta_completa += contenido
                print(contenido, end="")
        print()

        messages.append({"role": "assistant", "content": respuesta_completa})

        # Simular observación y decisión
        if "documentación" in respuesta_completa.lower():
            resultado_tool = buscar_documentacion(objetivo)
            print(f"\n[Herramienta] {resultado_tool}")
            messages.append({"role": "user", "content": resultado_tool})
        else:
            print("\n[Agente] Objetivo cumplido.")
            break

    return respuesta_completa

agente_harness("Buscar información sobre cómo configurar Spring AI con FreeLLMAPI")
```

#### Resultado esperado
El script debe imprimir:
1. El bucle del agente iterando: planificar, actuar, observar
2. La respuesta streaming con validación segura en cada iteración
3. La ejecución de la herramienta simulada de búsqueda de documentación
4. Mensaje de "Objetivo cumplido" cuando el agente termina

### Paso 3: Java + Spring AI — servicio y controlador REST
Incluir el código completo con su declaración package com.example.harness; tanto para HarnessAgentService.java (con @Tool(description = "...") y .stream().content()) como para HarnessAgentController.java (GET endpoints).

```java
package com.example.harness;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.stereotype.Service;

import java.util.Objects;

@Service
public class HarnessAgentService {

    private final ChatClient chatClient;

    public HarnessAgentService(ChatClient.Builder chatClientBuilder) {
        this.chatClient = chatClientBuilder.build();
    }

    @Tool(description = "Busca documentación técnica sobre un tema dado")
    public String buscarDocumentacion(String tema) {
        return "Documentación encontrada para: " + tema + " - Configuración de Spring AI con FreeLLMAPI en http://localhost:31415/v1";
    }

    public String ejecutarAgente(String objetivo) {
        return chatClient.prompt()
            .system("Eres un agente de IA. Sigue el bucle: Planificar → Actuar → Observar. Usa las herramientas disponibles para cumplir el objetivo.")
            .user(objetivo)
            .call()
            .content();
    }

    public String streamingAgente(String objetivo) {
        return String.join("", Objects.requireNonNull(
            chatClient.prompt()
                .system("Eres un agente de IA. Sigue el bucle: Planificar → Actuar → Observar. Usa las herramientas disponibles para cumplir el objetivo.")
                .user(objetivo)
                .stream()
                .content()
                .collectList()
                .block()
        ));
    }
}
```

```java
package com.example.harness;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/harness")
public class HarnessAgentController {

    private final HarnessAgentService service;

    public HarnessAgentController(HarnessAgentService service) {
        this.service = service;
    }

    @GetMapping("/agente")
    public String agente(@RequestParam String objetivo) {
        return service.ejecutarAgente(objetivo);
    }

    @GetMapping("/stream")
    public String stream(@RequestParam String objetivo) {
        return service.streamingAgente(objetivo);
    }

    @GetMapping("/documentacion")
    public String documentacion(@RequestParam String tema) {
        return service.buscarDocumentacion(tema);
    }
}
```

**Prompt para generar con Luna Code:**
```
Genera un servicio Spring AI con ChatClient y @Tool para un agente de IA con bucle Planificar-Actuar-Observar, y un controlador REST con tres endpoints:
1. GET /api/harness/agente - ejecución del agente con objetivo
2. GET /api/harness/stream - ejecución del agente con streaming .stream().content()
3. GET /api/harness/documentacion - búsqueda de documentación con @Tool(description = "...")
Usa el package com.example.harness y prompts consistentes con el ejemplo Python del agente harness.
```

### Paso 4: Ejecución y pruebas con curl
Incluir los comandos exactos (cd labs/java-spring-ai && mvn spring-boot:run en una terminal y curl http://localhost:8080/api/harness/... en otra).

```bash
# Terminal 1: Arrancar el servidor Spring Boot
cd labs/java-spring-ai && mvn spring-boot:run

# Terminal 2: Probar los endpoints
curl "http://localhost:8080/api/harness/agente?objetivo=Buscar información sobre cómo configurar Spring AI con FreeLLMAPI"
curl "http://localhost:8080/api/harness/stream?objetivo=Buscar información sobre cómo configurar Spring AI con FreeLLMAPI"
curl "http://localhost:8080/api/harness/documentacion?tema=Spring AI ChatClient"
```

#### Resultado esperado
- **Terminal 1**: Debe mostrar el arranque de Tomcat en el puerto 8080 con el mensaje "Started HarnessAgentApplication"
- **Terminal 2**:
  - `curl /api/harness/agente` debe devolver la respuesta del agente siguiendo el bucle Planificar → Actuar → Observar
  - `curl /api/harness/stream` debe devolver la respuesta streaming del agente
  - `curl /api/harness/documentacion` debe devolver la documentación encontrada para el tema

Todos los endpoints deben responder con status 200 OK y el contenido generado por el LLM a través de FreeLLMAPI.

## Recursos de Apoyo
- [LangChain - Harness Patterns](https://python.langchain.com/docs/concepts/#chains)
- [Spring AI - Tool Calling](https://docs.spring.io/spring-ai/reference/api/chatclient.html#_tool_calling)
- [MCP (Model Context Protocol)](https://modelcontextprotocol.io/)

## Checklist de Cierre
- [ ] Entiendo qué es un AI Harness y sus componentes
- [ ] Comprendo la diferencia entre chat tradicional y Agente de IA
- [ ] He creado un archivo COPILOT.md con instrucciones específicas
- [ ] He usado Luna Code en modo Plan para una tarea de refactorización
- [ ] He usado Luna Code en modo Auto para una tarea más compleja
- [ ] He verificado que los cambios compilan y pasan las pruebas
- [ ] He optimizado el flujo de trabajo con contexto y archivos de reglas
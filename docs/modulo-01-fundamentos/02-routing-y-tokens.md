# 1.2 Routing y Gestión de Tokens: Contexto y Fallbacks

**Duración estimada:** 30 minutos

## Objetivos
- Aprender a gestionar el contexto de la conversación
- Implementar estrategias de fallback para alta disponibilidad
- Gestionar límites de tokens y rate limits
- Optimizar el uso de FreeLLMAPI

## Teoría Directa

### Gestión de Contexto
Los LLMs no tienen memoria propia. Debemos enviar el historial de la conversación en cada petición.
- **Ventana de contexto**: Límite máximo de tokens que el modelo puede procesar.
- **Truncamiento**: Si el historial excede la ventana, debemos eliminar los mensajes más antiguos.

### Estrategias de Fallback
En entornos empresariales, la disponibilidad es crítica.
- **Circuit Breaker**: Si el servicio falla, detener peticiones temporalmente.
- **Retry Policy**: Reintentar peticiones con backoff exponencial.
- **Multi-model/Multi-provider**: Cambiar a un modelo secundario si el principal falla.

## Ejercicio Práctico

### Paso 1: Requisitos
Verificar que FreeLLMAPI está activo en http://localhost:31415 y que .env existe en la raíz con OPENAI_API_KEY real.

### Paso 2: Python — gestión de historial y streaming
Incluir el código completo de labs/python-ai-lab/02_context_management.py con load_dotenv apuntando al .env de la raíz y la validación segura if chunk.choices and chunk.choices[0].delta.content:.

```bash
# Terminal para ejecutar el script
cd labs/python-ai-lab && source .venv/bin/activate && python 02_context_management.py
```

```python
from pathlib import Path
from dotenv import load_dotenv

import os
from openai import OpenAI

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).resolve().parents[2]
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

# Configuración estándar
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "local-key"),
)

history = [
    {"role": "system", "content": "Eres un asistente técnico de Liferay."}
]

def chat(user_input):
    history.append({"role": "user", "content": user_input})

    # Limitar historial a los últimos 5 mensajes para no exceder tokens
    if len(history) > 6:
        history.pop(1)  # Mantiene el system prompt

    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "auto"),
        messages=history
    )

    answer = response.choices[0].message.content
    history.append({"role": "assistant", "content": answer})
    return answer

print(chat("Hola, tengo un error en Liferay."))
print(chat("¿Qué información necesitas para diagnosticarlo?"))

# Ejemplo de streaming con validación segura
print("\nRespuesta con streaming:")
stream = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "auto"),
    messages=[
        {"role": "system", "content": "Explica conceptos de IA de forma clara."},
        {"role": "user", "content": "¿Qué es el fine-tuning?"}
    ],
    stream=True
)

for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
print()
```

#### Resultado esperado
El script debe imprimir:
1. La respuesta del asistente técnico sobre el error en Liferay
2. La respuesta sobre qué información se necesita para diagnosticarlo
3. La respuesta streaming sobre fine-tuning, mostrando cada token en tiempo real sin saltos de línea innecesarios.

### Paso 3: Java + Spring AI — servicio y controlador REST
Incluir el código completo con su declaración package com.example.routing; tanto para ContextFallbackService.java (con @Tool(description = "..."), .stream().content() y BeanOutputConverter) como para ContextFallbackController.java (GET endpoints).

```java
package com.example.routing;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.client.advisor.MessageChatMemoryAdvisor;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.converter.BeanOutputConverter;
import org.springframework.stereotype.Service;

import java.util.LinkedHashMap;
import java.util.Map;

@Service
public class ContextFallbackService {

    private final ChatClient chatClient;
    private final BeanOutputConverter<Map<String, String>> converter;

    public ContextFallbackService(ChatClient.Builder chatClientBuilder, ChatMemory chatMemory) {
        this.converter = new BeanOutputConverter<>(LinkedHashMap.class);
        this.chatClient = chatClientBuilder
            .defaultAdvisors(new MessageChatMemoryAdvisor(chatMemory))
            .build();
    }

    public String chatWithHistory(String userInput) {
        return chatClient.prompt()
            .system("Eres un asistente técnico de Liferay. Gestiona el contexto de la conversación.")
            .user(userInput)
            .call()
            .content();
    }

    public String streamingWithFallback(String userInput) {
        return String.join("", chatClient.prompt()
            .system("Explica conceptos de IA de forma clara.")
            .user(userInput)
            .stream()
            .content()
            .collectList()
            .block()
        );
    }

    public Map<String, String> analyzeWithConverter(String log) {
        String prompt = "Analiza este log: '" + log + "'. " + converter.getFormat();
        String response = chatClient.prompt()
            .user(prompt)
            .call()
            .content();
        return converter.convert(response);
    }
}
```

```java
package com.example.routing;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/routing")
public class ContextFallbackController {

    private final ContextFallbackService service;

    public ContextFallbackController(ContextFallbackService service) {
        this.service = service;
    }

    @GetMapping("/chat")
    public String chat(@RequestParam String message) {
        return service.chatWithHistory(message);
    }

    @GetMapping("/stream")
    public String stream(@RequestParam String message) {
        return service.streamingWithFallback(message);
    }

    @GetMapping("/analyze")
    public Map<String, String> analyze(@RequestParam String log) {
        return service.analyzeWithConverter(log);
    }
}
```

**Prompt para generar con Luna Code:**
```
Genera un servicio Spring AI con ChatClient, MessageChatMemoryAdvisor y BeanOutputConverter, y un controlador REST con tres endpoints:
1. GET /api/routing/chat - gestión de historial de conversación
2. GET /api/routing/stream - petición streaming con .stream().content()
3. GET /api/routing/analyze - structured output con BeanOutputConverter
Usa el package com.example.routing y prompts consistentes con el ejemplo Python.
```

### Paso 4: Ejecución y pruebas con curl
Incluir los comandos exactos (cd labs/java-spring-ai && mvn spring-boot:run en una terminal y curl http://localhost:8080/api/routing/... en otra).

```bash
# Terminal 1: Arrancar el servidor Spring Boot
cd labs/java-spring-ai && mvn spring-boot:run

# Terminal 2: Probar los endpoints
curl "http://localhost:8080/api/routing/chat?message=Hola, tengo un error en Liferay."
curl "http://localhost:8080/api/routing/stream?message=¿Qué es el fine-tuning?"
curl "http://localhost:8080/api/routing/analyze?log=java.lang.NullPointerException en Liferay"
```

#### Resultado esperado
- **Terminal 1**: Debe mostrar el arranque de Tomcat en el puerto 8080 con el mensaje "Started ContextFallbackApplication"
- **Terminal 2**:
  - `curl /api/routing/chat` debe devolver la respuesta del asistente técnico gestionando el historial
  - `curl /api/routing/stream` debe devolver la respuesta streaming sobre fine-tuning
  - `curl /api/routing/analyze` debe devolver un JSON estructurado con el análisis del log

Todos los endpoints deben responder con status 200 OK y el contenido generado por el LLM a través de FreeLLMAPI.

## Recursos de Apoyo
- [Documentación OpenAI - Rate Limits](https://platform.openai.com/docs/guides/rate-limits)
- [Resilience4j Documentation](https://resilience4j.readme.io/)

## Checklist de Cierre
- [ ] Entiendo cómo gestionar el historial de conversación
- [ ] He implementado una lógica de truncamiento de historial
- [ ] Conozco las estrategias de fallback para entornos empresariales
- [ ] He configurado un ejemplo de reintento en Java
- [ ] Los ejemplos se ejecutan correctamente con FreeLLMAPI
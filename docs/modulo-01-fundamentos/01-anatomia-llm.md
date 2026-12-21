# 1.1 Anatomía de los LLM: Peticiones, Roles y Streaming

**Duración estimada:** 25 minutos

## Objetivos
- Comprender la estructura básica de las peticiones a LLMs
- Entender los roles system, user y assistant
- Aprender sobre gestión de tokens y streaming
- Implementar peticiones básicas en Java y Python

## Teoría Directa

### Estructura de una Petición LLM
Una petición a un LLM sigue un formato JSON estándar con los siguientes componentes clave:

```json
{
  "model": "auto",
  "messages": [
    {"role": "system", "content": "Eres un asistente útil"},
    {"role": "user", "content": "¿Qué es la inteligencia artificial?"}
  ],
  "temperature": 0.7,
  "stream": false
}
```

### Roles en las Conversaciones
- **System**: Define el comportamiento y personalidad del asistente
- **User**: Las preguntas o instrucciones del usuario
- **Assistant**: Las respuestas del modelo (usado en conversaciones continuas)

### Tokens y Streaming
- **Tokens**: Unidades de texto que el modelo procesa (palabras, sub-palabras)
- **Streaming**: Respuesta en tiempo real, token por token
- **Rate Limits**: Límites de peticiones por minuto

## Ejercicio Práctico

### Paso 1: Requisitos
Verificar que FreeLLMAPI está activo en http://localhost:31415 y que .env existe en la raíz con OPENAI_API_KEY real.

### Paso 2: Python — petición simple y streaming
Incluir el código completo de labs/python-ai-lab/01_basic_request.py con load_dotenv apuntando al .env de la raíz y la validación segura if chunk.choices and chunk.choices[0].delta.content:.

```bash
# Terminal para ejecutar el script
cd labs/python-ai-lab && source .venv/bin/activate && python 01_basic_request.py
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

# Petición simple
response = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "auto"),
    messages=[
        {"role": "system", "content": "Eres un experto en inteligencia artificial."},
        {"role": "user", "content": "Explica qué son los tokens en los LLMs en 3 puntos."}
    ],
    temperature=0.7,
    stream=False
)

print("Respuesta del LLM:")
print(response.choices[0].message.content)

# Petición con streaming
print("\nRespuesta con streaming:")
stream = client.chat.completions.create(
    model="auto",
    messages=[
        {"role": "system", "content": "Explica conceptos de IA de forma clara."},
        {"role": "user", "content": "¿Qué es el fine-tuning?"}
    ],
    stream=True
)

for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

#### Resultado esperado
El script debe imprimir:
1. La respuesta simple sobre tokens en 3 puntos
2. La respuesta streaming sobre fine-tuning, mostrando cada token en tiempo real sin saltos de línea innecesarios.

### Paso 3: Java + Spring AI — servicio y controlador REST
Incluir el código completo con su declaración package com.example.llm; tanto para BasicRequest.java (con .stream().content().collectList().block()) como para BasicRequestController.java (GET /api/ai/basic y GET /api/ai/stream).

```java
package com.example.llm;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.Objects;

@Service
public class BasicRequest {

    private final ChatClient chatClient;

    public BasicRequest(ChatClient.Builder chatClientBuilder) {
        this.chatClient = chatClientBuilder.build();
    }

    public String simpleRequest() {
        return chatClient.prompt()
            .system("Eres un experto en inteligencia artificial.")
            .user("Explica qué son los tokens en los LLMs en 3 puntos.")
            .call()
            .content();
    }

    public String streamingRequest() {
        return String.join("", Objects.requireNonNull(
            chatClient.prompt()
                .system("Explica conceptos de IA de forma clara.")
                .user("¿Qué es el fine-tuning?")
                .stream()
                .content()
                .collectList()
                .block()
        ));
    }
}
```

```java
package com.example.llm;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/ai")
public class BasicRequestController {

    private final BasicRequest basicRequest;

    public BasicRequestController(BasicRequest basicRequest) {
        this.basicRequest = basicRequest;
    }

    @GetMapping("/basic")
    public String basic() {
        return basicRequest.simpleRequest();
    }

    @GetMapping("/stream")
    public String stream() {
        return basicRequest.streamingRequest();
    }
}
```

**Prompt para generar con Luna Code:**
```
Genera un servicio Spring AI con ChatClient y un controlador REST con dos endpoints:
1. GET /api/ai/basic - petición simple
2. GET /api/ai/stream - petición streaming
Usa el mismo prompt que el ejemplo Python para mantener consistencia.
```

### Paso 4: Ejecución y pruebas con curl
Incluir los comandos exactos (cd labs/java-spring-ai && mvn spring-boot:run en una terminal y curl http://localhost:8080/api/ai/basic + curl http://localhost:8080/api/ai/stream en otra).

```bash
# Terminal 1: Arrancar el servidor Spring Boot
cd labs/java-spring-ai && mvn spring-boot:run

# Terminal 2: Probar los endpoints
curl http://localhost:8080/api/ai/basic
curl http://localhost:8080/api/ai/stream
```

#### Resultado esperado
- **Terminal 1**: Debe mostrar el arranque de Tomcat en el puerto 8080 con el mensaje "Started BasicRequestApplication"
- **Terminal 2**: 
  - `curl http://localhost:8080/api/ai/basic` debe devolver la respuesta simple sobre tokens en formato JSON
  - `curl http://localhost:8080/api/ai/stream` debe devolver la respuesta streaming sobre fine-tuning en formato JSON

Ambos endpoints deben responder con status 200 OK y el contenido de las respuestas generadas por el LLM.

## Recursos de Apoyo
- [HolaMundo - OpenAI Python](https://holamundo.io/openai)
- [MoureDev - OpenAI Tutorial](https://mouredev.com/openai)

## Checklist de Cierre
- [ ] Entiendo la estructura básica de peticiones LLM
- [ ] He implementado peticiones simples en Python
- [ ] He implementado peticiones con streaming
- [ ] He creado el equivalente en Java con Spring AI
- [ ] Los ejemplos se ejecutan correctamente con FreeLLMAPI
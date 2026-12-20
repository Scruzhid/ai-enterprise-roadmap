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

### Paso 1: Configuración del Entorno
Asegúrate de tener FreeLLMAPI corriendo en `http://localhost:31415/v1`

### Paso 2: Petición Básica en Python
Crea `labs/python-ai-lab/01_basic_request.py`:

```bash
# Terminal para ejecutar el script
source .venv/bin/activate
python labs/python-ai-lab/01_basic_request.py
```

```python
from pathlib import Path
from dotenv import load_dotenv

import os
from openai import OpenAI

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).parent.parent.parent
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
```

### Paso 3: Petición con Streaming
Modifica el archivo para incluir streaming:

```python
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

### Paso 4: Petición en Java
Crea `labs/java-spring-ai/src/main/java/com/example/llm/BasicRequest.java`:

```bash
# Terminal para ejecutar el proyecto Java
export OPENAI_BASE_URL=http://localhost:31415/v1
export OPENAI_API_KEY=local-key
export OPENAI_MODEL=auto
mvn spring-boot:run
```

```java
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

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
        StringBuilder response = new StringBuilder();
        ChatResponse streamResponse = chatClient.prompt()
            .system("Explica conceptos de IA de forma clara.")
            .user("¿Qué es el fine-tuning?")
            .stream()
            .call()
            .block();

        if (streamResponse != null) {
            response.append(streamResponse.getResult().getOutput().getContent());
        }
        return response.toString();
    }
}
```

## Recursos de Apoyo
- [HolaMundo - OpenAI Python](https://holamundo.io/openai)
- [MoureDev - OpenAI Tutorial](https://mouredev.com/openai)

## Checklist de Cierre
- [ ] Entiendo la estructura básica de peticiones LLM
- [ ] He implementado peticiones simples en Python
- [ ] He implementado peticiones con streaming
- [ ] He creado el equivalente en Java con Spring AI
- [ ] Los ejemplos se ejecutan correctamente con FreeLLMAPI
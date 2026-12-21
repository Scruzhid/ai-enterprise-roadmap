# 1.3 Structured Outputs: JSON Estricto

**Duración estimada:** 30 minutos

## Objetivos
- Obtener respuestas estructuradas (JSON) de los LLMs
- Usar Pydantic en Python para validación de esquemas
- Usar BeanOutputConverter en Spring AI para mapeo a objetos Java
- Garantizar la integridad de los datos en sistemas agénticos

## Teoría Directa

### ¿Por qué Structured Outputs?
Para integrar LLMs en sistemas empresariales, necesitamos que la salida sea procesable automáticamente (JSON), no texto libre.

### Pydantic (Python)
Permite definir modelos de datos que el LLM debe seguir.

### BeanOutputConverter (Spring AI)
Convierte automáticamente la respuesta del LLM en un POJO de Java.

## Ejercicio Práctico

### Paso 1: Requisitos
Verificar que FreeLLMAPI está activo en http://localhost:31415 y que .env existe en la raíz con OPENAI_API_KEY real.

### Paso 2: Python — esquema Pydantic y validación
Incluir el código completo de labs/python-ai-lab/03_structured_output.py con load_dotenv apuntando al .env de la raíz y la validación segura if chunk.choices and chunk.choices[0].delta.content: en cualquier bucle de streaming.

```bash
# Terminal para ejecutar el script
cd labs/python-ai-lab && source .venv/bin/activate && python 03_structured_output.py
```

```python
from pathlib import Path
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from openai import OpenAI
import json
import os

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).resolve().parents[2]
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

class DiagnosticoError(BaseModel):
    codigo_error: str = Field(description="Código de error detectado")
    severidad: str = Field(description="Alta, Media o Baja")
    descripcion: str = Field(description="Breve explicación del error")

# Configuración estándar
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "local-key"),
)

response = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "auto"),
    messages=[
        {"role": "system", "content": "Eres un experto en logs. Responde siempre en formato JSON."},
        {"role": "user", "content": "Analiza este log: 'java.lang.NullPointerException en Liferay'"}
    ],
    response_format={"type": "json_object"}
)

data = json.loads(response.choices[0].message.content)
diagnostico = DiagnosticoError(**data)
print(f"Error: {diagnostico.codigo_error}, Severidad: {diagnostico.severidad}")
print(f"Descripción: {diagnostico.descripcion}")

# Ejemplo de streaming con validación segura
print("\nRespuesta con streaming:")
stream = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "auto"),
    messages=[
        {"role": "system", "content": "Eres un experto en logs. Responde siempre en formato JSON."},
        {"role": "user", "content": "Analiza este log: 'java.lang.OutOfMemoryError en Liferay'"}
    ],
    response_format={"type": "json_object"},
    stream=True
)

for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
print()
```

#### Resultado esperado
El script debe imprimir:
1. Los campos del diagnóstico estructurado: código de error, severidad y descripción
2. La respuesta streaming en formato JSON, mostrando cada token en tiempo real sin saltos de línea innecesarios.

### Paso 3: Java + Spring AI — servicio y controlador REST
Incluir el código completo con su declaración package com.example.structured; tanto para DiagnosticoService.java (con BeanOutputConverter y .stream().content()) como para DiagnosticoController.java (GET endpoints).

```java
package com.example.structured;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.converter.BeanOutputConverter;
import org.springframework.stereotype.Service;

import java.util.LinkedHashMap;
import java.util.Map;

@Service
public class DiagnosticoService {

    private final ChatClient chatClient;
    private final BeanOutputConverter<Map<String, String>> converter;

    public DiagnosticoService(ChatClient.Builder chatClientBuilder) {
        this.converter = new BeanOutputConverter<>(LinkedHashMap.class);
        this.chatClient = chatClientBuilder.build();
    }

    public Map<String, String> analizarLog(String log) {
        String prompt = "Analiza este log: '" + log + "'. " + converter.getFormat();
        String response = chatClient.prompt()
            .system("Eres un experto en logs. Responde siempre en formato JSON.")
            .user(prompt)
            .call()
            .content();
        return converter.convert(response);
    }

    public String streamingAnalisis(String log) {
        return String.join("", chatClient.prompt()
            .system("Eres un experto en logs. Responde siempre en formato JSON.")
            .user("Analiza este log: '" + log + "'")
            .stream()
            .content()
            .collectList()
            .block()
        );
    }
}
```

```java
package com.example.structured;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/structured")
public class DiagnosticoController {

    private final DiagnosticoService service;

    public DiagnosticoController(DiagnosticoService service) {
        this.service = service;
    }

    @GetMapping("/analyze")
    public Map<String, String> analyze(@RequestParam String log) {
        return service.analizarLog(log);
    }

    @GetMapping("/stream")
    public String stream(@RequestParam String log) {
        return service.streamingAnalisis(log);
    }
}
```

**Prompt para generar con Luna Code:**
```
Genera un servicio Spring AI con ChatClient y BeanOutputConverter, y un controlador REST con dos endpoints:
1. GET /api/structured/analyze - análisis de log con BeanOutputConverter que devuelve JSON estructurado
2. GET /api/structured/stream - análisis de log con streaming .stream().content()
Usa el package com.example.structured y prompts consistentes con el ejemplo Python de Pydantic.
```

### Paso 4: Ejecución y pruebas con curl
Incluir los comandos exactos (cd labs/java-spring-ai && mvn spring-boot:run en una terminal y curl http://localhost:8080/api/structured/... en otra).

```bash
# Terminal 1: Arrancar el servidor Spring Boot
cd labs/java-spring-ai && mvn spring-boot:run

# Terminal 2: Probar los endpoints
curl "http://localhost:8080/api/structured/analyze?log=java.lang.NullPointerException en Liferay"
curl "http://localhost:8080/api/structured/stream?log=java.lang.OutOfMemoryError en Liferay"
```

#### Resultado esperado
- **Terminal 1**: Debe mostrar el arranque de Tomcat en el puerto 8080 con el mensaje "Started DiagnosticoApplication"
- **Terminal 2**:
  - `curl /api/structured/analyze` debe devolver un JSON estructurado con código_error, severidad y descripción
  - `curl /api/structured/stream` debe devolver la respuesta streaming en formato JSON

Todos los endpoints deben responder con status 200 OK y el contenido generado por el LLM a través de FreeLLMAPI.

## Recursos de Apoyo
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Spring AI - Output Converters](https://docs.spring.io/spring-ai/reference/api/chat/output-parser.html)

## Checklist de Cierre
- [ ] Entiendo la importancia de los Structured Outputs
- [ ] He implementado un modelo Pydantic para validación
- [ ] He usado BeanOutputConverter en Java
- [ ] He verificado que el LLM devuelve JSON válido
- [ ] Los ejemplos se ejecutan correctamente con FreeLLMAPI
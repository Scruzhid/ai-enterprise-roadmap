# 1.4 Lab: Analizador de Logs de Liferay

**Duración estimada:** 30 minutos

## Objetivos
- Aplicar todo lo aprendido en el módulo 1
- Crear un analizador de logs de Liferay/Tomcat
- Generar un diagnóstico estructurado en JSON
- Integrar el flujo en un script ejecutable

## Ejercicio Práctico: Analizador de Logs

### Paso 1: Requisitos
Verificar que FreeLLMAPI está activo en http://localhost:31415 y que .env existe en la raíz con OPENAI_API_KEY real.

### Paso 2: Preparar el Log de Prueba
Crea un archivo `labs/python-ai-lab/liferay_error.log`:
```text
2023-10-27 10:00:00,000 ERROR [http-nio-8080-exec-1][PortletServlet:119] javax.portlet.PortletException: java.lang.NullPointerException
    at com.liferay.portal.kernel.portlet.LiferayPortlet.doView(LiferayPortlet.java:123)
```

### Paso 3: Script Analizador
Crea `labs/python-ai-lab/04_log_analyzer.py`:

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

def analizar_log(log_content):
    # Configuración estándar
    client = OpenAI(
        base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1"),
        api_key=os.getenv("OPENAI_API_KEY", "local-key"),
    )

    prompt = f"""
    Analiza el siguiente log de Liferay y devuelve un JSON con:
    - tipo_error: (ej: NullPointerException)
    - componente: (ej: PortletServlet)
    - recomendacion: (breve paso para solucionar)

    Log: {log_content}
    """

    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "auto"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

# Ejemplo de streaming con validación segura
def analizar_log_streaming(log_content):
    client = OpenAI(
        base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1"),
        api_key=os.getenv("OPENAI_API_KEY", "local-key"),
    )

    prompt = f"""
    Analiza el siguiente log de Liferay y devuelve un JSON con:
    - tipo_error: (ej: NullPointerException)
    - componente: (ej: PortletServlet)
    - recomendacion: (breve paso para solucionar)

    Log: {log_content}
    """

    stream = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "auto"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        stream=True
    )

    resultado = ""
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            resultado += chunk.choices[0].delta.content
            print(chunk.choices[0].delta.content, end="")
    print()
    return json.loads(resultado)

with open("liferay_error.log", "r") as f:
    log = f.read()
    resultado = analizar_log(log)
    print(json.dumps(resultado, indent=2))
```

#### Resultado esperado
El script debe imprimir:
1. El diagnóstico estructurado en JSON con tipo_error, componente y recomendación
2. Si se usa la función de streaming, debe mostrar cada token en tiempo real sin saltos de línea innecesarios.

### Paso 4: Ejecución
Ejecuta el script:
```bash
cd labs/python-ai-lab && source .venv/bin/activate && python 04_log_analyzer.py
```

### Paso 5: Java + Spring AI — servicio y controlador REST
Incluir el código completo con su declaración package com.example.liferay; tanto para LogAnalyzerService.java (con @Tool(description = "...") y .stream().content()) como para LogAnalyzerController.java (GET endpoints).

```java
package com.example.liferay;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.stereotype.Service;

import java.util.Objects;

@Service
public class LogAnalyzerService {

    private final ChatClient chatClient;

    public LogAnalyzerService(ChatClient.Builder chatClientBuilder) {
        this.chatClient = chatClientBuilder.build();
    }

    @Tool(description = "Analiza un log de Liferay y devuelve un diagnóstico estructurado en JSON")
    public String analizarLog(String log) {
        return chatClient.prompt()
            .system("Eres un experto en logs de Liferay. Analiza el log y devuelve un JSON con tipo_error, componente y recomendacion.")
            .user("Analiza este log: " + log)
            .call()
            .content();
    }

    public String streamingAnalisis(String log) {
        return String.join("", Objects.requireNonNull(
            chatClient.prompt()
                .system("Eres un experto en logs de Liferay. Analiza el log y devuelve un JSON con tipo_error, componente y recomendacion.")
                .user("Analiza este log: " + log)
                .stream()
                .content()
                .collectList()
                .block()
        ));
    }
}
```

```java
package com.example.liferay;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/liferay")
public class LogAnalyzerController {

    private final LogAnalyzerService service;

    public LogAnalyzerController(LogAnalyzerService service) {
        this.service = service;
    }

    @GetMapping("/analyze")
    public String analyze(@RequestParam String log) {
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
Genera un servicio Spring AI con ChatClient y @Tool para análisis de logs de Liferay, y un controlador REST con dos endpoints:
1. GET /api/liferay/analyze - análisis de log con @Tool(description = "...")
2. GET /api/liferay/stream - análisis de log con streaming .stream().content()
Usa el package com.example.liferay y prompts consistentes con el ejemplo Python del analizador de logs.
```

### Paso 6: Ejecución y pruebas con curl
Incluir los comandos exactos (cd labs/java-spring-ai && mvn spring-boot:run en una terminal y curl http://localhost:8080/api/liferay/... en otra).

```bash
# Terminal 1: Arrancar el servidor Spring Boot
cd labs/java-spring-ai && mvn spring-boot:run

# Terminal 2: Probar los endpoints
curl "http://localhost:8080/api/liferay/analyze?log=java.lang.NullPointerException en Liferay PortletServlet"
curl "http://localhost:8080/api/liferay/stream?log=java.lang.OutOfMemoryError en Liferay"
```

#### Resultado esperado
- **Terminal 1**: Debe mostrar el arranque de Tomcat en el puerto 8080 con el mensaje "Started LogAnalyzerApplication"
- **Terminal 2**:
  - `curl /api/liferay/analyze` debe devolver un JSON con tipo_error, componente y recomendación
  - `curl /api/liferay/stream` debe devolver la respuesta streaming en formato JSON

Todos los endpoints deben responder con status 200 OK y el contenido generado por el LLM a través de FreeLLMAPI.

## Recursos de Apoyo
- [Liferay Troubleshooting Guide](https://learn.liferay.com/w/dxp/installation-and-upgrades/troubleshooting)

## Checklist de Cierre
- [ ] He creado un analizador de logs funcional
- [ ] El script devuelve un JSON estructurado
- [ ] He validado el diagnóstico con el LLM
- [ ] El flujo es reproducible y escalable
- [ ] He completado el Módulo 1 del roadmap
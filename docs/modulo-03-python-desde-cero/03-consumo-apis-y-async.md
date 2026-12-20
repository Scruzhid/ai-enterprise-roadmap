# 03. Consumo de APIs y Async/Await

**Duración estimada:** 25 minutos
**Nivel:** Principiante absoluto (Java a Python)

---

## 🎯 Objetivos

- Consumir APIs HTTP en Python
- Entender `async/await` en Python
- Usar el SDK oficial de OpenAI
- Conectar con FreeLLMAPI (http://localhost:31415/v1)
- Manejar respuestas asíncronas

---

## 📚 Teoría: Python vs Java

### 1. Consumo de APIs HTTP

**Java:**
```java
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpRequest.BodyPublishers;
import java.net.http.HttpResponse.BodyHandlers;

HttpClient client = HttpClient.newHttpClient();
HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create("https://api.example.com/data"))
    .header("Content-Type", "application/json")
    .POST(BodyPublishers.ofString("{\"key\":\"value\"}"))
    .build();

HttpResponse<String> response = client.send(request, BodyHandlers.ofString());
String cuerpo = response.body();
```

**Python:**
```python
import requests

response = requests.get("https://api.example.com/data")
cuerpo = response.text
status_code = response.status_code
```

**Diferencias:**
- Python usa `requests` (librería estándar de la comunidad)
- Python usa `response.text` en lugar de `response.body()`
- Python usa `response.status_code` para el código HTTP

### 2. Async/Await en Python

Python usa `asyncio` para operaciones asíncronas.

**Java:**
```java
public CompletableFuture<String> obtenerDatosAsync() {
    return CompletableFuture.supplyAsync(() -> {
        // Código asíncrono
        return "Datos";
    });
}
```

**Python:**
```python
import asyncio

async def obtener_datos_async():
    # Código asíncrono
    return "Datos"

# Ejecutar función asíncrona
datos = asyncio.run(obtener_datos_async())
```

**Diferencias:**
- Python usa `async def` para funciones asíncronas
- Python usa `await` para esperar resultados
- Python usa `asyncio.run()` para ejecutar funciones asíncronas

### 3. SDK Oficial de OpenAI

**Instalación:**
```bash
pip install openai
```

**Java:**
```java
import org.springframework.ai.openai.OpenAiChatClient;
import org.springframework.ai.openai.api.OpenAiApi;

OpenAiApi api = new OpenAiApi("http://localhost:31415/v1", "local-key");
OpenAiChatClient chatClient = new OpenAiChatClient(api);
String respuesta = chatClient.call("Hola");
```

**Python:**
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:31415/v1",
    api_key="local-key"
)

respuesta = client.chat.completions.create(
    model="auto",
    messages=[
        {"role": "user", "content": "Hola"}
    ]
)
```

**Diferencias:**
- Python usa `client.chat.completions.create()`
- Python usa `model="auto"` para FreeLLMAPI
- Python usa `messages` como lista de diccionarios

### 4. Cliente Asíncrono de OpenAI

**Instalación:**
```bash
pip install openai
```

**Python:**
```python
from openai import AsyncOpenAI

client = AsyncOpenAI(
    base_url="http://localhost:31415/v1",
    api_key="local-key"
)

async def generar_respuesta():
    respuesta = await client.chat.completions.create(
        model="auto",
        messages=[
            {"role": "user", "content": "Hola"}
        ]
    )
    return respuesta.choices[0].message.content

# Ejecutar
respuesta = asyncio.run(generar_respuesta())
print(respuesta)
```

---

## 🛠️ Ejercicio Práctico

### Objetivo
Crear un cliente asíncrono que:
1. Conecte con FreeLLMAPI usando el SDK oficial de OpenAI
2. Envíe mensajes de chat de forma asíncrona
3. Maneje respuestas y errores
4. Compare llamadas síncronas vs asíncronas

### Pasos

1. **Crea el archivo `labs/python-ai-lab/modulo03/03_cliente_llm_async.py`**

2. **Implementa la solución:**

```python
"""
Ejercicio: Consumo de APIs y Async/Await
Analogías con Java explicadas en comentarios
"""

import asyncio
import time
from openai import OpenAI, AsyncOpenAI
from openai import OpenAIError
import os

# Configuración desde variables de entorno
BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1")
API_KEY = os.getenv("OPENAI_API_KEY", "local-key")
MODEL = os.getenv("OPENAI_MODEL", "auto")


# 1. Cliente Síncrono de OpenAI
class ClienteLLMSync:
    """
    Cliente síncrono para llamadas a LLM.
    Analogía: Similar a OpenAiChatClient en Spring AI
    """

    def __init__(self, base_url: str, api_key: str, model: str):
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model = model

    def chat(self, mensaje: str) -> str:
        """
        Envía un mensaje al LLM y devuelve la respuesta.
        Analogía: Similar a chatClient.call() en Spring AI
        """
        try:
            respuesta = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": mensaje}
                ]
            )
            return respuesta.choices[0].message.content
        except OpenAIError as e:
            return f"Error: {e}"


# 2. Cliente Asíncrono de OpenAI
class ClienteLLMAync:
    """
    Cliente asíncrono para llamadas a LLM.
    Analogía: Similar a AsyncOpenAiChatClient en Spring AI
    """

    def __init__(self, base_url: str, api_key: str, model: str):
        self.client = AsyncOpenAI(base_url=base_url, api_key=api_key)
        self.model = model

    async def chat(self, mensaje: str) -> str:
        """
        Envía un mensaje al LLM de forma asíncrona.
        Analogía: Similar a chatClient.call() pero asíncrono
        """
        try:
            respuesta = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": mensaje}
                ]
            )
            return respuesta.choices[0].message.content
        except OpenAIError as e:
            return f"Error: {e}"


# 3. Función para medir tiempo de ejecución
def medir_tiempo(funcion, *args, **kwargs):
    """
    Mide el tiempo de ejecución de una función.
    Analogía: Similar a @Timed en Java
    """
    inicio = time.time()
    resultado = funcion(*args, **kwargs)
    fin = time.time()
    tiempo = fin - inicio
    return resultado, tiempo


# 4. Función para realizar múltiples llamadas síncronas
def llamadas_sincronas(cliente: ClienteLLMSync, mensajes: list[str]) -> list[str]:
    """
    Realiza múltiples llamadas síncronas al LLM.
    Analogía: Similar a un bucle for con chatClient.call()
    """
    respuestas = []
    for mensaje in mensajes:
        respuesta, tiempo = medir_tiempo(cliente.chat, mensaje)
        respuestas.append(respuesta)
        print(f"Mensaje: {mensaje[:30]}... | Tiempo: {tiempo:.2f}s")
    return respuestas


# 5. Función para realizar múltiples llamadas asíncronas
async def llamadas_asincronas(cliente: ClienteLLMAync, mensajes: list[str]) -> list[str]:
    """
    Realiza múltiples llamadas asíncronas al LLM.
    Analogía: Similar a un bucle for con await chatClient.call()
    """
    respuestas = []
    for mensaje in mensajes:
        respuesta, tiempo = medir_tiempo(cliente.chat, mensaje)
        respuestas.append(respuesta)
        print(f"Mensaje: {mensaje[:30]}... | Tiempo: {tiempo:.2f}s")
    return respuestas


def main():
    print("=" * 70)
    print("Ejercicio: Consumo de APIs y Async/Await")
    print("=" * 70)
    print(f"Base URL: {BASE_URL}")
    print(f"Modelo: {MODEL}")
    print("=" * 70)

    # Mensajes de prueba
    mensajes = [
        "¿Cuál es la capital de Francia?",
        "¿Qué es Python?",
        "Explícame la diferencia entre Java y Python en 3 puntos."
    ]

    # 1. Cliente Síncrono
    print("\n1. Cliente Síncrono:")
    print("-" * 70)
    cliente_sync = ClienteLLMSync(BASE_URL, API_KEY, MODEL)
    respuestas_sync = llamadas_sincronas(cliente_sync, mensajes)

    # 2. Cliente Asíncrono
    print("\n2. Cliente Asíncrono:")
    print("-" * 70)
    cliente_async = ClienteLLMAync(BASE_URL, API_KEY, MODEL)
    respuestas_async = asyncio.run(llamadas_asincronas(cliente_async, mensajes))

    # 3. Comparación de tiempos
    print("\n3. Comparación de Tiempos:")
    print("-" * 70)
    print("Nota: En este caso, las llamadas son síncronas porque FreeLLMAPI")
    print("no soporta streaming. En APIs reales, async puede ser más rápido.")

    # 4. Mostrar respuestas
    print("\n4. Respuestas del LLM:")
    print("-" * 70)
    for i, (mensaje, respuesta) in enumerate(zip(mensajes, respuestas_sync)):
        print(f"\nMensaje {i+1}: {mensaje}")
        print(f"Respuesta: {respuesta[:200]}...")

    # 5. Prueba de error
    print("\n5. Prueba de Error:")
    print("-" * 70)
    cliente_error = ClienteLLMSync("http://localhost:9999/v1", API_KEY, MODEL)
    respuesta_error = cliente_error.chat("Test de error")
    print(f"Respuesta con error: {respuesta_error}")


if __name__ == "__main__":
    main()
```

3. **Ejecuta el script:**
```bash
cd labs/python-ai-lab
source venv/bin/activate
python modulo03/03_cliente_llm_async.py
```

4. **Prueba con FreeLLMAPI:**
```bash
# Asegúrate de que FreeLLMAPI esté corriendo en http://localhost:31415/v1
curl http://localhost:31415/v1/models
```

---

## 📖 Recursos de Apoyo

- **HolaMundo:** OpenAI Python SDK
- **MoureDev:** Async/Await en Python
- **Documentación OpenAI:** https://platform.openai.com/docs

---

## ✅ Checklist de Cierre

- [ ] Puedes crear un cliente síncrono de OpenAI
- [ ] Puedes crear un cliente asíncrono de OpenAI
- [ ] Entiendes la diferencia entre `async def` y `def`
- [ ] Sabes usar `await` para esperar resultados
- [ ] Has ejecutado el script de ejemplo exitosamente
- [ ] Has verificado la conexión con FreeLLMAPI

"""
Ejercicio: Consumo de APIs y Async/Await
Analogías con Java explicadas en comentarios
"""

from pathlib import Path
from dotenv import load_dotenv

import asyncio
import time
from openai import OpenAI, AsyncOpenAI
from openai import OpenAIError
import os

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).parent.parent.parent
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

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

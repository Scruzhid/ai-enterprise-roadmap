"""
Prueba de conexión a FreeLLMAPI (OpenAI compatible)
Lee .env desde la raíz del proyecto y hace una petición en streaming.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


def main():
    # Cargar variables de entorno desde la raíz del proyecto
    project_root = Path(__file__).parent.parent.parent
    env_path = project_root / ".env"
    load_dotenv(dotenv_path=env_path)

    # Configurar cliente OpenAI
    base_url = os.getenv("OPENAI_BASE_URL", "http://localhost:3001/v1")
    api_key = os.getenv("OPENAI_API_KEY", "local-key")
    model = os.getenv("OPENAI_MODEL", "auto")

    print(f"Conectando a: {base_url}")
    print(f"Modelo: {model}")
    print("-" * 50)

    client = OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    # Hacer petición en streaming
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "Eres un asistente útil y conciso."},
                {"role": "user", "content": "Hola, ¿qué tal? Responde en 5 palabras o menos."}
            ],
            stream=True,
        )

        print("Respuesta (streaming):")
        print("-" * 50)
        for chunk in stream:
            if chunk.choices[0].delta.content:
                print(chunk.choices[0].delta.content, end="", flush=True)
        print("\n" + "-" * 50)
        print("✅ Conexión exitosa con FreeLLMAPI")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nVerifica que:")
        print("1. FreeLLMAPI esté corriendo en http://localhost:3001")
        print("2. El archivo .env exista en la raíz del proyecto")
        print("3. La variable OPENAI_BASE_URL esté configurada correctamente")


if __name__ == "__main__":
    main()

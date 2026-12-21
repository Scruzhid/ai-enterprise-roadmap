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
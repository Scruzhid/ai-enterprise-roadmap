"""
Ejercicio: Embeddings y RAG Simple
Analogías con Java explicadas en comentarios
"""

from pathlib import Path
from dotenv import load_dotenv

import numpy as np
import json
from openai import OpenAI

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).parent.parent.parent
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

# Configuración
BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1")
API_KEY = os.getenv("OPENAI_API_KEY", "local-key")
MODEL = os.getenv("OPENAI_MODEL", "auto")


# 1. Cliente de OpenAI
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


# 2. Generar embedding de un texto
def generar_embedding(texto: str) -> list[float]:
    """
    Genera un embedding para un texto usando OpenAI.
    Analogía: Similar a embeddingModel.embed() en Spring AI
    """
    respuesta = client.embeddings.create(
        model=MODEL,
        input=texto
    )
    return respuesta.data[0].embedding


# 3. Calcular similitud coseno entre dos vectores
def similitud_coseno(v1: list[float], v2: list[float]) -> float:
    """
    Calcula la similitud coseno entre dos vectores.
    Analogía: Similar a CosineSimilarity.calculate() en Spring AI
    """
    v1_np = np.array(v1)
    v2_np = np.array(v2)
    return np.dot(v1_np, v2_np) / (np.linalg.norm(v1_np) * np.linalg.norm(v2_np))


# 4. Indexador de Documentos
class DocumentIndex:
    """
    Clase para indexar documentos y realizar búsquedas.
    Analogía: Similar a VectorStore en Spring AI
    """

    def __init__(self):
        self.documentos: list[str] = []
        self.embeddings: list[list[float]] = []
        self.nombres: list[str] = []

    def agregar_documento(self, nombre: str, contenido: str) -> None:
        """
        Agrega un documento al índice.
        Analogía: Similar a vectorStore.add() en Spring AI
        """
        self.nombres.append(nombre)
        self.documentos.append(contenido)
        self.embeddings.append(generar_embedding(contenido))
        print(f"✓ Documento '{nombre}' agregado al índice")

    def buscar(self, pregunta: str, top_k: int = 3) -> list[tuple[str, float]]:
        """
        Busca documentos similares a una pregunta.
        Analogía: Similar a vectorStore.similaritySearch() en Spring AI
        """
        # Generar embedding de la pregunta
        pregunta_embedding = generar_embedding(pregunta)

        # Calcular similitudes
        similitudes = [
            similitud_coseno(pregunta_embedding, emb)
            for emb in self.embeddings
        ]

        # Encontrar documentos más similares
        indices = sorted(range(len(similitudes)), key=lambda i: similitudes[i], reverse=True)[:top_k]

        # Retornar documentos con sus similitudes
        resultados = [(self.nombres[i], similitudes[i]) for i in indices]
        return resultados


# 5. Generar respuesta con contexto
def generar_respuesta_con_contexto(pregunta: str, contexto: str) -> str:
    """
    Genera una respuesta usando el contexto proporcionado.
    Analogía: Similar a chatClient.prompt().context().call() en Spring AI
    """
    respuesta = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": f"Responde a la pregunta usando SOLO la siguiente información:\n\n{contexto}"
            },
            {
                "role": "user",
                "content": pregunta
            }
        ]
    )
    return respuesta.choices[0].message.content


def main():
    print("=" * 70)
    print("Ejercicio: Embeddings y RAG Simple")
    print("=" * 70)

    # Crear índice
    indice = DocumentIndex()

    # 1. Agregar documentos de prueba
    print("\n1. Indexando documentos...")
    print("-" * 70)

    documentos = {
        "API REST": """
        Una API REST (Representational State Transfer) es un estilo arquitectónico para diseñar servicios web.
        Utiliza métodos HTTP estándar (GET, POST, PUT, DELETE) para realizar operaciones CRUD.
        Los endpoints suelen seguir el formato: /recursos/{id}
        """,
        "Spring Boot": """
        Spring Boot es un framework de Java que simplifica la creación de aplicaciones web.
        Se basa en Spring Framework pero elimina la necesidad de configuración XML compleja.
        Usa anotaciones como @RestController, @Service, @Repository.
        """,
        "Python Async": """
        Python async/await permite ejecutar operaciones asíncronas de forma eficiente.
        Usa async def para funciones asíncronas y await para esperar resultados.
        Mejora el rendimiento en I/O-bound operations.
        """
    }

    for nombre, contenido in documentos.items():
        indice.agregar_documento(nombre, contenido)

    # 2. Realizar búsquedas
    print("\n2. Realizando búsquedas...")
    print("-" * 70)

    preguntas = [
        "¿Cuál es la capital de Francia?",
        "¿Qué es Python?",
        "Explícame la diferencia entre Java y Python en 3 puntos."
    ]

    for pregunta in preguntas:
        print(f"\nPregunta: {pregunta}")
        print("-" * 70)

        # Buscar documentos similares
        resultados = indice.buscar(pregunta, top_k=2)

        print("Documentos recuperados:")
        for nombre, similitud in resultados:
            print(f"  - {nombre} (similitud: {similitud:.3f})")

        # Generar respuesta
        contexto = "\n".join([doc for doc, _ in resultados])
        respuesta = generar_respuesta_con_contexto(pregunta, contexto)

        print("\nRespuesta del LLM:")
        print(respuesta)
        print("=" * 70)


if __name__ == "__main__":
    main()

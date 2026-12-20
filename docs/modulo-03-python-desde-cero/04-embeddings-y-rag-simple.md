# 04. Embeddings y RAG Simple

**Duración estimada:** 25 minutos
**Nivel:** Principiante absoluto (Java a Python)

---

## 🎯 Objetivos

- Entender qué son los embeddings
- Comprender la similitud coseno
- Construir un pipeline RAG simple
- Indexar documentos y responder preguntas
- Aplicar RAG a documentación técnica

---

## 📚 Teoría: Embeddings y RAG

### 1. ¿Qué son los Embeddings?

Los embeddings son representaciones numéricas de texto que capturan el significado semántico.

**Concepto:**
- Cada palabra/frase se convierte en un vector de números
- Palabras con significado similar tienen vectores cercanos
- Similaridad semántica = cercanía en el espacio vectorial

**Java:**
```java
// En Spring AI, embeddings se generan con:
EmbeddingModel embeddingModel = new OpenAiEmbeddingModel(api);
List<Double> embedding = embeddingModel.embed("Hola mundo");
// Resultado: [0.012, -0.453, 0.789, ...] (vector de 1536 dimensiones)
```

**Python:**
```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:31415/v1", api_key="local-key")

respuesta = client.embeddings.create(
    model="auto",
    input="Hola mundo"
)

embedding = respuesta.data[0].embedding
# Resultado: [0.012, -0.453, 0.789, ...] (vector de 1536 dimensiones)
```

### 2. Similitud Coseno

La similitud coseno mide qué tan similares son dos vectores.

**Fórmula:**
```
similitud_coseno = (A · B) / (||A|| * ||B||)
```

**Java:**
```java
double similitud = CosineSimilarity.calculate(embedding1, embedding2);
// Resultado: 0.85 (más cercano a 1 = más similar)
```

**Python:**
```python
import numpy as np

def similitud_coseno(v1: list[float], v2: list[float]) -> float:
    """Calcula la similitud coseno entre dos vectores."""
    v1_np = np.array(v1)
    v2_np = np.array(v2)
    return np.dot(v1_np, v2_np) / (np.linalg.norm(v1_np) * np.linalg.norm(v2_np))

similitud = similitud_coseno(embedding1, embedding2)
# Resultado: 0.85
```

### 3. Pipeline RAG (Retrieval-Augmented Generation)

RAG combina:
1. **Embeddings:** Convertir documentos a vectores
2. **Recuperación:** Buscar documentos similares a la pregunta
3. **Generación:** Usar los documentos recuperados para responder

**Flujo:**
```
Pregunta → Embedding → Búsqueda en índice → Documentos recuperados → LLM → Respuesta
```

**Java:**
```java
// 1. Generar embedding de la pregunta
List<Double> preguntaEmbedding = embeddingModel.embed("¿Qué es RAG?");

// 2. Buscar documentos similares
List<Document> documentos = vectorStore.similaritySearch(
    SearchRequest.query("¿Qué es RAG?").withTopK(3)
);

// 3. Generar respuesta con contexto
String respuesta = chatClient.prompt()
    .user(u -> u.text("Responde usando: {context}")
        .context(documents))
    .call()
    .content();
```

**Python:**
```python
# 1. Generar embedding de la pregunta
respuesta = client.embeddings.create(
    model="auto",
    input="¿Qué es RAG?"
)
pregunta_embedding = respuesta.data[0].embedding

# 2. Buscar documentos similares (similitud coseno)
similitudes = [similitud_coseno(pregunta_embedding, doc_embedding) for doc_embedding in embeddings]
indices_similares = sorted(range(len(similitudes)), key=lambda i: similitudes[i], reverse=True)[:3]

# 3. Generar respuesta con contexto
contexto = "\n".join([documentos[i] for i in indices_similares])
respuesta_llm = client.chat.completions.create(
    model="auto",
    messages=[
        {"role": "system", "content": "Responde usando la siguiente información: " + contexto},
        {"role": "user", "content": "¿Qué es RAG?"}
    ]
)
```

### 4. RAG en Python (Sin librerías externas)

```python
import numpy as np
from openai import OpenAI

# 1. Generar embeddings
client = OpenAI(base_url="http://localhost:31415/v1", api_key="local-key")

def generar_embedding(texto: str) -> list[float]:
    respuesta = client.embeddings.create(
        model="auto",
        input=texto
    )
    return respuesta.data[0].embedding

# 2. Calcular similitud coseno
def similitud_coseno(v1: list[float], v2: list[float]) -> float:
    v1_np = np.array(v1)
    v2_np = np.array(v2)
    return np.dot(v1_np, v2_np) / (np.linalg.norm(v1_np) * np.linalg.norm(v2_np))

# 3. Pipeline RAG
def rag(pregunta: str, documentos: list[str], top_k: int = 3) -> str:
    # Generar embedding de la pregunta
    pregunta_embedding = generar_embedding(pregunta)

    # Calcular similitudes
    similitudes = [
        similitud_coseno(pregunta_embedding, generar_embedding(doc))
        for doc in documentos
    ]

    # Encontrar documentos más similares
    indices = sorted(range(len(similitudes)), key=lambda i: similitudes[i], reverse=True)[:top_k]

    # Construir contexto
    contexto = "\n".join([documentos[i] for i in indices])

    # Generar respuesta
    respuesta = client.chat.completions.create(
        model="auto",
        messages=[
            {"role": "system", "content": "Responde usando la siguiente información:\n" + contexto},
            {"role": "user", "content": pregunta}
        ]
    )

    return respuesta.choices[0].message.content
```

---

## 🛠️ Ejercicio Práctico

### Objetivo
Crear un sistema RAG simple que:
1. Indexe documentos técnicos (documentación de APIs)
2. Genere embeddings para cada documento
3. Recupere documentos similares a una pregunta
4. Genere una respuesta usando el contexto recuperado

### Pasos

1. **Crea el archivo `labs/python-ai-lab/modulo03/04_rag_documentacion.py`**

2. **Implementa la solución:**

```python
"""
Ejercicio: Embeddings y RAG Simple
Analogías con Java explicadas en comentarios
"""

import numpy as np
import json
from pathlib import Path
from openai import OpenAI

# Configuración
BASE_URL = "http://localhost:31415/v1"
API_KEY = "local-key"
MODEL = "auto"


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


# 4. Indexar documentos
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
        "¿Qué es una API REST?",
        "¿Cómo funciona Spring Boot?",
        "¿Cuál es la diferencia entre sync y async en Python?"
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
        contexto = "\n\n".join([doc for doc, _ in resultados])
        respuesta = generar_respuesta_con_contexto(pregunta, contexto)

        print("\nRespuesta del LLM:")
        print(respuesta)
        print("=" * 70)


if __name__ == "__main__":
    main()
```

3. **Ejecuta el script:**
```bash
cd labs/python-ai-lab
source venv/bin/activate
python modulo03/04_rag_documentacion.py
```

4. **Verifica los resultados:**
```bash
# Deberías ver documentos recuperados y respuestas generadas
```

---

## 📖 Recursos de Apoyo

- **HolaMundo:** Embeddings explicados
- **MoureDev:** RAG en Python
- **Documentación OpenAI:** https://platform.openai.com/docs/guides/embeddings

---

## ✅ Checklist de Cierre

- [ ] Entiendes qué son los embeddings
- [ ] Puedes generar embeddings con OpenAI
- [ ] Sabes calcular similitud coseno
- [ ] Puedes construir un pipeline RAG simple
- [ ] Has ejecutado el script de ejemplo exitosamente
- [ ] Has verificado los documentos recuperados

# 05. Lab: Buscador de Documentación con RAG

**Duración estimada:** 30 minutos
**Nivel:** Intermedio (aplicación práctica)

---

## 🎯 Objetivos

- Crear un buscador de documentación completo
- Indexar archivos Markdown de arquitectura/APIs
- Implementar búsqueda semántica con embeddings
- Generar respuestas citando la fuente exacta
- Integrar todo en un sistema RAG funcional

---

## 📚 Teoría: Arquitectura del Sistema

### 1. Arquitectura del Buscador

```
┌─────────────────┐
│   Usuario       │
└────────┬────────┘
         │ Pregunta
         ↓
┌─────────────────┐
│  Indexador      │
│  (Embeddings)   │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Búsqueda       │
│  (Similitud)    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Generador LLM  │
│  (Respuesta)    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Respuesta con  │
│  Citas          │
└─────────────────┘
```

### 2. Componentes

1. **Indexador:** Lee archivos Markdown y genera embeddings
2. **Búsqueda:** Busca documentos similares a la pregunta
3. **Generador:** Usa el contexto para generar respuestas
4. **Citas:** Muestra las fuentes de la información

---

## 🛠️ Ejercicio Práctico

### Objetivo
Crear un buscador de documentación que:
1. Lee archivos Markdown de una carpeta
2. Genera embeddings para cada documento
3. Permite buscar documentos por pregunta
4. Genera respuestas con citas a las fuentes

### Pasos

1. **Crea el archivo `labs/python-ai-lab/modulo03/05_lab_buscador_docs.py`**

2. **Implementa la solución:**

```python
"""
Lab: Buscador de Documentación con RAG
Sistema completo para buscar y responder preguntas sobre documentación técnica
"""

import os
import json
import numpy as np
from pathlib import Path
from openai import OpenAI
from typing import List, Tuple, Dict

# Configuración
BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:31415/v1")
API_KEY = os.getenv("OPENAI_API_KEY", "local-key")
MODEL = os.getenv("OPENAI_MODEL", "auto")
CARPETA_DOCS = "modulo03/docs"


# Cliente de OpenAI
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


# 1. Generar embedding de un texto
def generar_embedding(texto: str) -> List[float]:
    """Genera un embedding para un texto."""
    respuesta = client.embeddings.create(
        model=MODEL,
        input=texto
    )
    return respuesta.data[0].embedding


# 2. Calcular similitud coseno
def similitud_coseno(v1: List[float], v2: List[float]) -> float:
    """Calcula la similitud coseno entre dos vectores."""
    v1_np = np.array(v1)
    v2_np = np.array(v2)
    return np.dot(v1_np, v2_np) / (np.linalg.norm(v1_np) * np.linalg.norm(v2_np))


# 3. Indexador de Documentos
class DocumentIndex:
    """Clase para indexar y buscar documentos."""

    def __init__(self, carpeta_docs: str):
        self.carpeta_docs = carpeta_docs
        self.documentos: List[Dict] = []
        self.embeddings: List[List[float]] = []

    def cargar_documentos(self) -> None:
        """Carga todos los archivos Markdown de la carpeta."""
        print(f"\n📂 Cargando documentos desde: {self.carpeta_docs}")
        print("-" * 70)

        for archivo in Path(self.carpeta_docs).glob("*.md"):
            try:
                with open(archivo, "r", encoding="utf-8") as f:
                    contenido = f.read()
                    nombre = archivo.stem

                    # Generar embedding del documento
                    embedding = generar_embedding(contenido)

                    self.documentos.append({
                        "nombre": nombre,
                        "contenido": contenido,
                        "ruta": str(archivo)
                    })
                    self.embeddings.append(embedding)

                    print(f"✓ {nombre}.md ({len(contenido)} caracteres)")
            except Exception as e:
                print(f"✗ Error leyendo {archivo}: {e}")

        print(f"\n✓ Total documentos indexados: {len(self.documentos)}")

    def buscar(self, pregunta: str, top_k: int = 3) -> List[Tuple[Dict, float]]:
        """Busca documentos similares a la pregunta."""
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
        resultados = [(self.documentos[i], similitudes[i]) for i in indices]
        return resultados


# 4. Generador de Respuestas
class RespuestaGenerador:
    """Genera respuestas con contexto y citas."""

    def __init__(self, model: str):
        self.model = model

    def generar(self, pregunta: str, contexto: str) -> str:
        """Genera una respuesta usando el contexto."""
        respuesta = client.chat.completions.create(
            model=self.model,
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

    def generar_con_citas(self, pregunta: str, resultados: List[Tuple[Dict, float]]) -> str:
        """Genera una respuesta con citas a las fuentes."""
        # Construir contexto
        contexto = ""
        for doc, similitud in resultados:
            contexto += f"\n\n---\n\n# {doc['nombre']}\n\n{doc['contenido']}\n\n---\n\n"

        # Generar respuesta
        respuesta = self.generar(pregunta, contexto)

        # Agregar citas
        respuesta_citas = f"**Respuesta:**\n\n{respuesta}\n\n**Fuentes:**\n\n"
        for doc, similitud in resultados:
            respuesta_citas += f"- {doc['nombre']} (similitud: {similitud:.3f})\n"

        return respuesta_citas


# 5. Interfaz de Usuario
class InterfazBuscador:
    """Interfaz de usuario para el buscador."""

    def __init__(self, index: DocumentIndex, generador: RespuestaGenerador):
        self.index = index
        self.generador = generador

    def mostrar_menu(self) -> None:
        """Muestra el menú principal."""
        print("\n" + "=" * 70)
        print("🔍 BUSCADOR DE DOCUMENTACIÓN CON RAG")
        print("=" * 70)
        print("\nOpciones:")
        print("1. Buscar documento")
        print("2. Salir")
        print("-" * 70)

    def buscar(self) -> None:
        """Realiza una búsqueda."""
        pregunta = input("\n📝 Escribe tu pregunta: ").strip()

        if not pregunta:
            print("✗ La pregunta no puede estar vacía")
            return

        print("\n🔍 Buscando documentos similares...")
        resultados = self.index.buscar(pregunta, top_k=3)

        if not resultados:
            print("✗ No se encontraron documentos similares")
            return

        print(f"\n✓ Se encontraron {len(resultados)} documentos similares:")
        for i, (doc, similitud) in enumerate(resultados, 1):
            print(f"  {i}. {doc['nombre']} (similitud: {similitud:.3f})")

        # Generar respuesta
        print("\n🤖 Generando respuesta...")
        respuesta = self.generador.generar_con_citas(pregunta, resultados)

        print("\n" + "=" * 70)
        print("RESPUESTA:")
        print("=" * 70)
        print(respuesta)
        print("=" * 70)

    def ejecutar(self) -> None:
        """Ejecuta el buscador."""
        while True:
            self.mostrar_menu()
            opcion = input("\nSelecciona una opción: ").strip()

            if opcion == "1":
                self.buscar()
            elif opcion == "2":
                print("\n👋 ¡Hasta luego!")
                break
            else:
                print("✗ Opción inválida")


def main():
    print("=" * 70)
    print("LAB: Buscador de Documentación con RAG")
    print("=" * 70)

    # Crear carpeta de documentos si no existe
    carpeta_docs = Path(CARPETA_DOCS)
    carpeta_docs.mkdir(parents=True, exist_ok=True)

    # Crear documentos de prueba
    print("\n📝 Creando documentos de prueba...")
    print("-" * 70)

    documentos_prueba = {
        "arquitectura": """
        # Arquitectura del Sistema

        ## Patrones Arquitectónicos

        El sistema utiliza el patrón **Microservicios** para la escalabilidad y desacoplamiento.

        ### Ventajas
        - Escalabilidad horizontal
        - Desacoplamiento de componentes
        - Independencia de tecnologías

        ### Desventajas
        - Complejidad de coordinación
        - Mayor consumo de recursos
        - Dificultad de debugging distribuido
        """,
        "api_rest": """
        # API REST

        ## Conceptos Básicos

        Una API REST (Representational State Transfer) es un estilo arquitectónico para diseñar servicios web.

        ## Endpoints

        | Método | Endpoint | Descripción |
        |--------|----------|-------------|
        | GET    | /api/v1/usuarios | Listar usuarios |
        | POST   | /api/v1/usuarios | Crear usuario |
        | GET    | /api/v1/usuarios/{id} | Obtener usuario |
        | PUT    | /api/v1/usuarios/{id} | Actualizar usuario |
        | DELETE | /api/v1/usuarios/{id} | Eliminar usuario |

        ## Autenticación

        Se utiliza **JWT** (JSON Web Tokens) para la autenticación.
        """,
        "spring_ai": """
        # Spring AI

        ## Introducción

        Spring AI es un framework de IA para Java que integra modelos de lenguaje con Spring Boot.

        ## Características

        - Soporte para múltiples modelos de IA
        - Integración con Spring Boot
        - Soporte para embeddings
        - Soporte para RAG (Retrieval-Augmented Generation)

        ## Ejemplo Básico

        ```java
        @Service
        public class ChatService {
            private final OpenAiChatClient chatClient;

            public ChatService(OpenAiChatClient chatClient) {
                this.chatClient = chatClient;
            }

            public String chat(String mensaje) {
                return chatClient.call(mensaje);
            }
        }
        ```
        """,
        "python_async": """
        # Python Async/Await

        ## Conceptos

        Python async/await permite ejecutar operaciones asíncronas de forma eficiente.

        ## Sintaxis

        ```python
        async def funcion_async():
            await realizar_operacion()
            return resultado
        ```

        ## Uso

        ```python
        import asyncio

        async def main():
            resultado = await funcion_async()
            print(resultado)

        asyncio.run(main())
        ```

        ## Ventajas

        - Mejor rendimiento en I/O-bound operations
        - Código más limpio y legible
        - Escalabilidad mejorada
        """
    }

    for nombre, contenido in documentos_prueba.items():
        ruta = carpeta_docs / f"{nombre}.md"
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(contenido)
        print(f"✓ {nombre}.md creado")

    # Crear indexador
    print("\n" + "=" * 70)
    index = DocumentIndex(CARPETA_DOCS)
    index.cargar_documentos()

    # Crear generador
    generador = RespuestaGenerador(MODEL)

    # Crear interfaz
    interfaz = InterfazBuscador(index, generador)

    # Ejecutar
    interfaz.ejecutar()


if __name__ == "__main__":
    main()
```

3. **Crea la carpeta de documentos:**
```bash
mkdir -p labs/python-ai-lab/modulo03/docs
```

4. **Ejecuta el buscador:**
```bash
cd labs/python-ai-lab
source venv/bin/activate
python modulo03/05_lab_buscador_docs.py
```

5. **Prueba diferentes preguntas:**
```
1. ¿Qué es una API REST?
2. ¿Cuáles son las ventajas de Spring AI?
3. ¿Cómo funciona Python async/await?
4. ¿Qué patrones arquitectónicos usa el sistema?
```

---

## 📖 Recursos de Apoyo

- **HolaMundo:** RAG completo en Python
- **MoureDev:** Proyectos con RAG
- **Documentación OpenAI:** https://platform.openai.com/docs

---

## ✅ Checklist de Cierre

- [ ] Has creado la carpeta de documentos
- [ ] Has ejecutado el buscador exitosamente
- [ ] Has realizado búsquedas con diferentes preguntas
- [ ] Has verificado las respuestas con citas
- [ ] Entiendes la arquitectura del sistema RAG
- [ ] Puedes explicar cada componente del buscador

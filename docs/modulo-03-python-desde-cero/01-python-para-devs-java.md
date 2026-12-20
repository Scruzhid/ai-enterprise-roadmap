# 01. Python para Desarrolladores Java

**Duración estimada:** 25 minutos
**Nivel:** Principiante absoluto (Java a Python)

---

## 🎯 Objetivos

- Comprender la sintaxis básica de Python y diferencias con Java
- Entender la indentación como estructura del código
- Aprender tipado dinámico con Type Hints
- Comparar listas/diccionarios con ArrayList/HashMap
- Configurar entornos virtuales (venv) y gestionar dependencias (pip vs Maven)

---

## 📚 Teoría: Python vs Java

### 1. Sintaxis Básica

**Java:**
```java
public class Main {
    public static void main(String[] args) {
        System.out.println("Hola Mundo");
    }
}
```

**Python:**
```python
def main():
    print("Hola Mundo")

if __name__ == "__main__":
    main()
```

**Diferencias clave:**
- Python usa `def` para funciones, Java usa `public static void`
- Python usa `print()` para salida, Java usa `System.out.println()`
- Python no usa punto y coma `;` al final de línea
- Python usa dos puntos `:` para bloques de código

### 2. Indentación (Espaciado)

Python **NO usa llaves** `{}` para agrupar bloques. Usa la indentación (espacios o tabuladores).

```python
# ❌ Incorrecto en Python
if True:
print("Esto fallará")

# ✅ Correcto
if True:
    print("Esto funciona")
    print("Indentación es obligatoria")
```

**Regla:** Usa 4 espacios por nivel de indentación (PEP 8).

### 3. Tipado Dinámico con Type Hints

Python es un lenguaje **tipado dinámico** (el tipo se infiere en tiempo de ejecución), pero desde Python 3.5 podemos usar **Type Hints** para documentar tipos.

**Java:**
```java
String nombre = "Juan";
List<String> lista = new ArrayList<>();
Map<String, Integer> mapa = new HashMap<>();
```

**Python:**
```python
nombre: str = "Juan"
lista: list[str] = []  # Python 3.9+
mapa: dict[str, int] = {}
```

**Type Hints en funciones:**
```python
def saludar(nombre: str, edad: int) -> str:
    return f"Hola {nombre}, tienes {edad} años"

resultado: str = saludar("Ana", 30)
```

### 4. Listas vs ArrayList

**Java:**
```java
List<String> lista = new ArrayList<>();
lista.add("Elemento 1");
lista.add("Elemento 2");
String elemento = lista.get(0);
lista.remove(0);
```

**Python:**
```python
lista: list[str] = []
lista.append("Elemento 1")
lista.append("Elemento 2")
elemento = lista[0]
lista.pop(0)  # Equivalente a remove(0)
```

**Diferencias:**
- Python usa `append()` en lugar de `add()`
- Python usa `pop()` en lugar de `remove()` para eliminar por índice
- Python usa corchetes `[]` para acceso, Java usa `get()`

### 5. Diccionarios vs HashMap

**Java:**
```java
Map<String, Integer> mapa = new HashMap<>();
mapa.put("clave", 100);
Integer valor = mapa.get("clave");
mapa.remove("clave");
```

**Python:**
```python
mapa: dict[str, int] = {}
mapa["clave"] = 100
valor = mapa.get("clave")
del mapa["clave"]  # Equivalente a remove()
```

**Diferencias:**
- Python usa corchetes `[]` para acceso y asignación
- Python usa `del` en lugar de `remove()` para diccionarios
- Python usa `get()` con valor por defecto: `mapa.get("clave", 0)`

### 6. Entornos Virtuales (venv)

Python usa **venv** para crear entornos virtuales aislados, similar a Maven para Java.

```bash
# Crear entorno virtual
cd labs/python-ai-lab
python -m venv venv

# Activar entorno (Linux/Mac)
source venv/bin/activate

# Activar entorno (Windows)
venv\Scripts\activate

# Verificar que estás en el entorno virtual
which python  # Debería mostrar venv/bin/python
```

### 7. Gestión de Dependencias (pip vs Maven)

**Maven (Java):**
```xml
<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
</dependencies>
```

**pip (Python):**
```bash
pip install fastapi uvicorn
```

**Crear requirements.txt:**
```bash
pip freeze > requirements.txt
```

**Instalar dependencias desde requirements.txt:**
```bash
pip install -r requirements.txt
```

---

## 🛠️ Ejercicio Práctico

### Objetivo
Crear un script Python que:
1. Defina una función que reciba una lista de nombres y devuelva una lista con los nombres en mayúsculas
2. Use un diccionario para contar la frecuencia de cada letra en una cadena
3. Muestre los resultados por consola

### Pasos

1. **Crea el archivo `labs/python-ai-lab/modulo03/01_fundamentos_java_to_python.py`**

2. **Implementa la solución:**

```python
"""
Ejercicio: Python para Desarrolladores Java
Analogías con Java explicadas en comentarios
"""

def convertir_a_mayusculas(nombres: list[str]) -> list[str]:
    """
    Convierte una lista de nombres a mayúsculas.
    Analogía: Similar a un método que recibe una List<String> y devuelve una nueva List<String>
    """
    nombres_mayusculas: list[str] = []
    for nombre in nombres:
        nombres_mayusculas.append(nombre.upper())
    return nombres_mayusculas

def contar_frecuencia_letras(texto: str) -> dict[str, int]:
    """
    Cuenta la frecuencia de cada letra en un texto.
    Analogía: Similar a un HashMap<Character, Integer> para contar frecuencias
    """
    frecuencia: dict[str, int] = {}
    for letra in texto.lower():
        if letra.isalpha():  # Solo letras, ignora espacios y signos
            frecuencia[letra] = frecuencia.get(letra, 0) + 1
    return frecuencia

def main():
    # Ejemplo 1: Listas vs ArrayList
    print("=" * 50)
    print("Ejemplo 1: Listas en Python")
    print("=" * 50)

    nombres_java: list[str] = ["Juan", "Ana", "Carlos", "María"]
    print(f"Lista original (analogía ArrayList): {nombres_java}")

    nombres_mayusculas = convertir_a_mayusculas(nombres_java)
    print(f"Lista convertida a mayúsculas: {nombres_mayusculas}")

    # Ejemplo 2: Diccionarios vs HashMap
    print("\n" + "=" * 50)
    print("Ejemplo 2: Diccionarios en Python")
    print("=" * 50)

    texto = "Hola Mundo Python"
    print(f"Texto: {texto}")

    frecuencia = contar_frecuencia_letras(texto)
    print(f"Frecuencia de letras (analogía HashMap): {frecuencia}")

    # Ejemplo 3: Type Hints
    print("\n" + "=" * 50)
    print("Ejemplo 3: Type Hints")
    print("=" * 50)

    edad: int = 30
    nombre: str = "Ana"
    es_estudiante: bool = False

    print(f"Nombre: {nombre}, Edad: {edad}, Es estudiante: {es_estudiante}")

    # Ejemplo 4: Acceso a elementos
    print("\n" + "=" * 50)
    print("Ejemplo 4: Acceso a elementos")
    print("=" * 50)

    lista: list[str] = ["Elemento 1", "Elemento 2", "Elemento 3"]
    print(f"Primer elemento (lista[0]): {lista[0]}")
    print(f"Último elemento (lista[-1]): {lista[-1]}")
    print(f"Elementos del medio (lista[1:3]): {lista[1:3]}")

    # Ejemplo 5: Métodos de lista
    print("\n" + "=" * 50)
    print("Ejemplo 5: Métodos de lista")
    print("=" * 50)

    lista: list[str] = ["A", "B", "C"]
    print(f"Lista original: {lista}")

    lista.append("D")  # Analogía: add()
    print(f"Después de append('D'): {lista}")

    lista.insert(1, "X")  # Insertar en posición específica
    print(f"Después de insert(1, 'X'): {lista}")

    elemento_eliminado = lista.pop(2)  # Analogía: remove() por índice
    print(f"Elemento eliminado (pop(2)): {elemento_eliminado}")
    print(f"Lista después de pop(2): {lista}")

if __name__ == "__main__":
    main()
```

3. **Ejecuta el script:**
```bash
cd labs/python-ai-lab
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
python modulo03/01_fundamentos_java_to_python.py
```

---

## 📖 Recursos de Apoyo

- **HolaMundo:** Python para principiantes
- **MoureDev:** Python desde cero
- **PEP 8:** Guía de estilo de Python (https://pep8.org/)

---

## ✅ Checklist de Cierre

- [ ] Entiendes la diferencia entre indentación y llaves
- [ ] Puedes crear listas y diccionarios en Python
- [ ] Sabes usar Type Hints en Python
- [ ] Puedes crear y activar un entorno virtual venv
- [ ] Sabes instalar dependencias con pip
- [ ] Has ejecutado el script de ejemplo exitosamente

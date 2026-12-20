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

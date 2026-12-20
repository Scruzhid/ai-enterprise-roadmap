# 02. Clases, Pydantic y JSON

**Duración estimada:** 25 minutos
**Nivel:** Principiante absoluto (Java a Python)

---

## 🎯 Objetivos

- Crear clases en Python comparadas con Java
- Entender `@dataclass` y su relación con Java Record/DTOs
- Usar Pydantic para validación de datos
- Leer y escribir archivos JSON
- Manejar excepciones con `try/except`

---

## 📚 Teoría: Python vs Java

### 1. Clases en Python

**Java:**
```java
public class Persona {
    private String nombre;
    private int edad;

    public Persona(String nombre, int edad) {
        this.nombre = nombre;
        this.edad = edad;
    }

    public String getNombre() { return nombre; }
    public void setNombre(String nombre) { this.nombre = nombre; }
    public int getEdad() { return edad; }
    public void setEdad(int edad) { this.edad = edad; }
}
```

**Python:**
```python
class Persona:
    def __init__(self, nombre: str, edad: int):
        self.nombre = nombre
        self.edad = edad

    def get_nombre(self) -> str:
        return self.nombre

    def set_nombre(self, nombre: str) -> None:
        self.nombre = nombre
```

**Diferencias:**
- Python usa `__init__` en lugar de constructores
- Python usa `self` como primer parámetro (equivalente a `this`)
- Python usa `None` como tipo de retorno para métodos void

### 2. @dataclass (Python 3.7+)

`@dataclass` genera automáticamente métodos `__init__`, `__repr__`, `__eq__`, etc.

**Java:**
```java
public record Persona(String nombre, int edad) {}
```

**Python:**
```python
from dataclasses import dataclass

@dataclass
class Persona:
    nombre: str
    edad: int

# Uso
persona = Persona("Juan", 30)
print(persona)  # Persona(nombre='Juan', edad=30)
```

**Ventajas de @dataclass:**
- Código más conciso
- Genera automáticamente métodos útiles
- Similar a Java Record

### 3. Pydantic: Validación de Datos

Pydantic es una librería para validar y serializar datos, similar a Jackson en Java.

**Instalación:**
```bash
pip install pydantic
```

**Java:**
```java
public class Persona {
    private String nombre;
    private int edad;

    public Persona(String nombre, int edad) {
        if (nombre == null || nombre.isEmpty()) {
            throw new IllegalArgumentException("Nombre no puede ser vacío");
        }
        if (edad < 0 || edad > 150) {
            throw new IllegalArgumentException("Edad inválida");
        }
        this.nombre = nombre;
        this.edad = edad;
    }
}
```

**Python con Pydantic:**
```python
from pydantic import BaseModel, Field, ValidationError

class Persona(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    edad: int = Field(..., ge=0, le=150)

# Uso
try:
    persona = Persona(nombre="Juan", edad=30)
    print(persona)
except ValidationError as e:
    print(f"Error de validación: {e}")
```

**Ventajas de Pydantic:**
- Validación automática de tipos
- Mensajes de error claros
- Serialización/deserialización JSON automática
- Similar a Jackson en Java

### 4. Lectura y Escritura de Archivos JSON

**Java:**
```java
import com.fasterxml.jackson.databind.ObjectMapper;

// Escribir JSON
ObjectMapper mapper = new ObjectMapper();
mapper.writeValue(new File("persona.json"), persona);

// Leer JSON
Persona persona = mapper.readValue(new File("persona.json"), Persona.class);
```

**Python:**
```python
import json
from pathlib import Path

# Escribir JSON
persona = {"nombre": "Juan", "edad": 30}
with open("persona.json", "w", encoding="utf-8") as f:
    json.dump(persona, f, indent=2)

# Leer JSON
with open("persona.json", "r", encoding="utf-8") as f:
    persona = json.load(f)
```

**Diferencias:**
- Python usa `with` para manejo de archivos (context manager)
- Python usa `json.dump()` para escribir, `json.load()` para leer
- Python usa `encoding="utf-8"` explícitamente

### 5. Manejo de Excepciones (try/except)

**Java:**
```java
try {
    File archivo = new File("datos.json");
    ObjectMapper mapper = new ObjectMapper();
    Persona persona = mapper.readValue(archivo, Persona.class);
} catch (IOException e) {
    e.printStackTrace();
} catch (JsonProcessingException e) {
    e.printStackTrace();
}
```

**Python:**
```python
try:
    with open("datos.json", "r", encoding="utf-8") as f:
        datos = json.load(f)
except FileNotFoundError:
    print("El archivo no existe")
except json.JSONDecodeError:
    print("El archivo no es JSON válido")
except Exception as e:
    print(f"Error inesperado: {e}")
```

**Diferencias:**
- Python usa `except` en lugar de `catch`
- Python usa `as` para asignar la excepción a una variable
- Python usa `...` (elipsis) para excepciones genéricas

---

## 🛠️ Ejercicio Práctico

### Objetivo
Crear una aplicación que:
1. Defina una clase `Usuario` usando `@dataclass`
2. Defina un modelo Pydantic `UsuarioValidado` con validaciones
3. Cree un archivo JSON con usuarios
4. Lea el archivo JSON y valide los datos
5. Maneje excepciones adecuadamente

### Pasos

1. **Crea el archivo `labs/python-ai-lab/modulo03/02_pydantic_dto_parser.py`**

2. **Implementa la solución:**

```python
"""
Ejercicio: Clases, Pydantic y JSON
Analogías con Java explicadas en comentarios
"""

from dataclasses import dataclass
from pydantic import BaseModel, Field, ValidationError
import json
from pathlib import Path

# 1. Clase con @dataclass (analogía a Java Record/DTO)
@dataclass
class Usuario:
    """
    Clase de datos simple usando @dataclass.
    Analogía: Similar a un Java Record o DTO
    """
    id: int
    nombre: str
    email: str
    edad: int

    def __str__(self) -> str:
        return f"Usuario(id={self.id}, nombre='{self.nombre}', email='{self.email}', edad={self.edad})"


# 2. Modelo Pydantic con validaciones
class UsuarioValidado(BaseModel):
    """
    Modelo Pydantic con validaciones automáticas.
    Analogía: Similar a un DTO con validaciones de Jackson
    """
    id: int = Field(..., gt=0, description="ID debe ser mayor que 0")
    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre no puede estar vacío")
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$", description="Email inválido")
    edad: int = Field(..., ge=0, le=120, description="Edad debe estar entre 0 y 120")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "nombre": "Juan Pérez",
                "email": "juan@example.com",
                "edad": 30
            }
        }


# 3. Función para crear archivo JSON
def crear_archivo_json(ruta: str, usuarios: list[dict]) -> None:
    """
    Crea un archivo JSON con la lista de usuarios.
    Analogía: Similar a ObjectMapper.writeValue() en Java
    """
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(usuarios, f, indent=2, ensure_ascii=False)
    print(f"✓ Archivo '{ruta}' creado exitosamente")


# 4. Función para leer archivo JSON
def leer_archivo_json(ruta: str) -> list[dict]:
    """
    Lee un archivo JSON y devuelve la lista de usuarios.
    Analogía: Similar a ObjectMapper.readValue() en Java
    """
    with open(ruta, "r", encoding="utf-8") as f:
        usuarios = json.load(f)
    print(f"✓ Archivo '{ruta}' leído exitosamente")
    return usuarios


# 5. Función para validar usuarios con Pydantic
def validar_usuarios(usuarios: list[dict]) -> list[UsuarioValidado]:
    """
    Valida una lista de usuarios usando Pydantic.
    Analogía: Similar a validaciones de DTO en Java
    """
    usuarios_validados = []
    for usuario_dict in usuarios:
        try:
            usuario = UsuarioValidado(**usuario_dict)
            usuarios_validados.append(usuario)
        except ValidationError as e:
            print(f"✗ Error validando usuario {usuario_dict}: {e}")
    return usuarios_validados


# 6. Función para guardar usuarios válidos en archivo
def guardar_usuarios_validados(ruta: str, usuarios: list[UsuarioValidado]) -> None:
    """
    Guarda usuarios válidos en un archivo JSON.
    Analogía: Similar a serialización a JSON en Java
    """
    usuarios_dict = [usuario.model_dump() for usuario in usuarios]
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(usuarios_dict, f, indent=2, ensure_ascii=False)
    print(f"✓ {len(usuarios)} usuarios válidos guardados en '{ruta}'")


def main():
    print("=" * 60)
    print("Ejercicio: Clases, Pydantic y JSON")
    print("=" * 60)

    # 1. Crear datos de prueba
    print("\n1. Creando datos de prueba...")
    usuarios_brutos = [
        {"id": 1, "nombre": "Juan Pérez", "email": "juan@example.com", "edad": 30},
        {"id": 2, "nombre": "", "email": "ana@example.com", "edad": 25},  # Nombre vacío (inválido)
        {"id": 3, "nombre": "María García", "email": "maria@example.com", "edad": 28},
        {"id": 4, "nombre": "Carlos López", "email": "carlos@example.com", "edad": 35},
        {"id": 5, "nombre": "Pedro Ruiz", "email": "pedro@example.com", "edad": 40},
    ]

    # 2. Crear archivo JSON
    print("\n2. Creando archivo JSON...")
    ruta_archivo = "modulo03/usuarios.json"
    crear_archivo_json(ruta_archivo, usuarios_brutos)

    # 3. Leer archivo JSON
    print("\n3. Leyendo archivo JSON...")
    usuarios_leidos = leer_archivo_json(ruta_archivo)

    # 4. Validar usuarios
    print("\n4. Validando usuarios con Pydantic...")
    usuarios_validados = validar_usuarios(usuarios_leidos)

    # 5. Mostrar resultados
    print("\n5. Resultados:")
    print(f"   - Total usuarios: {len(usuarios_leidos)}")
    print(f"   - Usuarios válidos: {len(usuarios_validados)}")
    print(f"   - Usuarios inválidos: {len(usuarios_leidos) - len(usuarios_validados)}")

    print("\nUsuarios válidos:")
    for usuario in usuarios_validados:
        print(f"   - {usuario}")

    # 6. Guardar usuarios válidos
    print("\n6. Guardando usuarios válidos...")
    ruta_validados = "modulo03/usuarios_validados.json"
    guardar_usuarios_validados(ruta_validados, usuarios_validados)

    # 7. Mostrar archivos creados
    print("\n7. Archivos creados:")
    for archivo in ["modulo03/usuarios.json", "modulo03/usuarios_validados.json"]:
        ruta_completa = Path(archivo)
        if ruta_completa.exists():
            tamano = ruta_completa.stat().st_size
            print(f"   - {archivo} ({tamano} bytes)")


if __name__ == "__main__":
    main()
```

3. **Ejecuta el script:**
```bash
cd labs/python-ai-lab
source venv/bin/activate
python modulo03/02_pydantic_dto_parser.py
```

4. **Verifica los archivos creados:**
```bash
cat modulo03/usuarios.json
cat modulo03/usuarios_validados.json
```

---

## 📖 Recursos de Apoyo

- **HolaMundo:** Pydantic para principiantes
- **MoureDev:** Python avanzado con Pydantic
- **Documentación Pydantic:** https://docs.pydantic.dev/

---

## ✅ Checklist de Cierre

- [ ] Entiendes la diferencia entre `class` y `@dataclass`
- [ ] Puedes crear modelos Pydantic con validaciones
- [ ] Sabes leer y escribir archivos JSON
- [ ] Manejas excepciones con `try/except`
- [ ] Has ejecutado el script de ejemplo exitosamente
- [ ] Has verificado los archivos JSON generados

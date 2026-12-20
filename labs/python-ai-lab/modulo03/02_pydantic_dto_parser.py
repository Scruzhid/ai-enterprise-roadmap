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

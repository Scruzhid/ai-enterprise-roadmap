# 03 - Model Context Protocol (MCP)

**Duración estimada:** 30 minutos
**Nivel:** Intermedio

---

## 🎯 Objetivos

- Entender qué es MCP y por qué es el estándar actual de interoperabilidad en IA
- Comprender la arquitectura Cliente-Servidor MCP (Tools, Resources, Prompts)
- Implementar un servidor MCP sencillo en Python
- Conectar un cliente MCP desde Java (Spring AI)

---

## 📚 Teoría: ¿Qué es MCP?

### 3.1 El Problema que Resuelve MCP

Antes de MCP, cada integración con un LLM requería código personalizado:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   LLM A     │────►│  API B      │────►│  Servicio C │
│   LLM B     │────►│  API B      │────►│  Servicio C │
│   LLM C     │────►│  API B      │────►│  Servicio C │
└─────────────┘     └─────────────┘     └─────────────┘
```

**Problema:** Cada LLM necesita su propio conector para cada servicio.

**Solución MCP:** Un protocolo estándar que permite que cualquier LLM se conecte a cualquier servicio:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   LLM A     │     │   Servidor  │     │  Servicio   │
│   LLM B     │────►│   MCP       │────►│  A          │
│   LLM C     │     │   (estándar)│     │  Servicio   │
└─────────────┘     └─────────────┘     │  B          │
                                        │  Servicio   │
                                        │  C          │
                                        └─────────────┘
```

**MCP = Model Context Protocol** es un estándar abierto (anteriormente de Anthropic) que define cómo los modelos de IA acceden a datos y herramientas externos.

---

### 3.2 Arquitectura Cliente-Servidor MCP

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENTE MCP (LLM)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌───────────────────┐   │
│  │   LLM       │  │   Cliente   │  │   Aplicación      │   │
│  │   (Spring   │  │   MCP       │  │   (Java/Python)   │   │
│  │   AI)       │  │   (SDK)     │  │                   │   │
│  └─────────────┘  └─────────────┘  └───────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ JSON-RPC 2.0
                              │ (stdio o HTTP/SSE)
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   SERVIDOR MCP                              │
│  ┌─────────────┐  ┌─────────────┐  ┌───────────────────┐   │
│  │   Tools     │  │ Resources   │  │   Prompts         │   │
│  │   (acciones)│  │   (datos)   │  │   (plantillas)    │   │
│  └─────────────┘  └─────────────┘  └───────────────────┘   │
│  ┌───────────────────────────────────────────────────────┐ │
│  │   Sistema de archivos, Base de datos, APIs, etc.      │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

#### 1. Tools (Herramientas)

Las **Tools** son acciones que el LLM puede ejecutar:

```python
# Ejemplo de Tool en Python (MCP)
@server.tool()
def leer_archivo(ruta: str) -> str:
    """Lee el contenido de un archivo"""
    with open(ruta, 'r') as f:
        return f.read()
```

**Analogía con Java:**
- `@server.tool()` = `@Tool` en Spring AI
- `def leer_archivo()` = método Java con `@Tool`
- `ruta: str` = parámetro con tipo (como `String ruta`)

#### 2. Resources (Recursos)

Los **Resources** son datos que el LLM puede leer:

```python
# Ejemplo de Resource en Python (MCP)
@server.resource("archivo://{ruta}")
def obtener_archivo(ruta: str) -> str:
    """Obtiene el contenido de un archivo como recurso"""
    with open(ruta, 'r') as f:
        return f.read()
```

**Diferencia con Tools:**
- **Tools:** El LLM decide cuándo ejecutar (acción)
- **Resources:** El cliente solicita datos (lectura pasiva)

#### 3. Prompts (Plantillas)

Los **Prompts** son plantillas reutilizables:

```python
# Ejemplo de Prompt en Python (MCP)
@server.prompt()
def analizar_codigo(codigo: str) -> str:
    """Plantilla para analizar código"""
    return f"""
    Analiza el siguiente código y detecta problemas:
    
    {codigo}
    
    Devuelve un informe estructurado en Markdown.
    """
```

---

### 3.3 ¿Por qué MCP es el Estándar Actual?

| Característica | Sin MCP | Con MCP |
|----------------|---------|---------|
| Conectores | Uno por LLM y servicio | Uno por servicio |
| Interoperabilidad | Baja | Alta |
| Seguridad | Personalizada | Estándar |
| Descubrimiento | Manual | Automático |
| Comunidad | Fragmentada | Unificada |

**Ventajas de MCP:**
1. **Interoperabilidad:** Cualquier LLM compatible con MCP puede usar cualquier servidor MCP
2. **Seguridad:** Control de permisos centralizado en el servidor
3. **Descubrimiento:** Los clientes pueden descubrir automáticamente qué tools/resources/prompts ofrece un servidor
4. **Ecosistema:** Creciente comunidad de servidores MCP (filesystem, GitHub, Slack, PostgreSQL, etc.)

---

## 🛠️ Ejercicio Práctico: Servidor MCP en Python

### Objetivo
Crear un servidor MCP sencillo que exponga:
1. Una Tool para leer archivos
2. Un Resource para obtener metadatos de archivos
3. Un Prompt para analizar código

### Paso 1: Instalar dependencias

```bash
# En labs/python-ai-lab/
pip install mcp[cli]
```

### Paso 2: Crear el servidor MCP

```python
# labs/python-ai-lab/modulo04/servidor_mcp_archivos.py
"""
Servidor MCP para operaciones de archivos.
Analogía con Java: Es como un @RestController con @Tool
"""

from mcp.server.fastmcp import FastMCP
from pathlib import Path
import os
import json

# Crear servidor MCP (analogía: @SpringBootApplication)
mcp = FastMCP("servidor-archivos")

# Directorio base permitido (seguridad)
DIRECTORIO_BASE = Path("/tmp/mcp-files").resolve()

# ============================================================================
# TOOLS (Acciones que el LLM puede ejecutar)
# Analogía Java: Métodos con @Tool
# ============================================================================

@mcp.tool()
def leer_archivo(ruta: str) -> str:
    """
    Lee el contenido de un archivo de texto.
    
    Analogía Java:
    @Tool(description = "Lee un archivo de texto")
    public String leerArchivo(String ruta) { ... }
    """
    # Validar ruta (evitar path traversal)
    ruta_absoluta = Path(ruta).resolve()
    
    if not str(ruta_absoluta).startswith(str(DIRECTORIO_BASE)):
        return "ERROR: Ruta fuera del directorio permitido"
    
    # Verificar que el archivo existe
    if not ruta_absoluta.exists():
        return f"ERROR: El archivo no existe: {ruta}"
    
    # Verificar que es un archivo (no directorio)
    if not ruta_absoluta.is_file():
        return f"ERROR: La ruta no es un archivo: {ruta}"
    
    # Leer contenido
    try:
        with open(ruta_absoluta, 'r', encoding='utf-8') as f:
            contenido = f.read()
        return contenido
    except PermissionError:
        return "ERROR: Permiso denegado al leer el archivo"
    except Exception as e:
        return f"ERROR: {str(e)}"


@mcp.tool()
def listar_archivos(directorio: str) -> str:
    """
    Lista los archivos en un directorio.
    
    Analogía Java:
    @Tool(description = "Lista archivos en un directorio")
    public List<String> listarArchivos(String directorio) { ... }
    """
    ruta_absoluta = Path(directorio).resolve()
    
    if not str(ruta_absoluta).startswith(str(DIRECTORIO_BASE)):
        return "ERROR: Ruta fuera del directorio permitido"
    
    if not ruta_absoluta.exists():
        return f"ERROR: El directorio no existe: {directorio}"
    
    if not ruta_absoluta.is_dir():
        return f"ERROR: La ruta no es un directorio: {directorio}"
    
    archivos = []
    for item in ruta_absoluta.iterdir():
        archivos.append({
            "nombre": item.name,
            "tipo": "archivo" if item.is_file() else "directorio",
            "tamano": item.stat().st_size if item.is_file() else 0
        })
    
    return json.dumps(archivos, indent=2, ensure_ascii=False)


@mcp.tool()
def escribir_archivo(ruta: str, contenido: str) -> str:
    """
    Escribe contenido en un archivo.
    
    Analogía Java:
    @Tool(description = "Escribe contenido en un archivo")
    public void escribirArchivo(String ruta, String contenido) { ... }
    """
    ruta_absoluta = Path(ruta).resolve()
    
    if not str(ruta_absoluta).startswith(str(DIRECTORIO_BASE)):
        return "ERROR: Ruta fuera del directorio permitido"
    
    try:
        # Crear directorios padre si no existen
        ruta_absoluta.parent.mkdir(parents=True, exist_ok=True)
        
        with open(ruta_absoluta, 'w', encoding='utf-8') as f:
            f.write(contenido)
        
        return f"Archivo escrito exitosamente: {ruta}"
    except Exception as e:
        return f"ERROR: {str(e)}"


# ============================================================================
# RESOURCES (Datos que el LLM puede leer)
# Analogía Java: Endpoints GET que devuelven datos
# ============================================================================

@mcp.resource("archivo://{ruta}")
def obtener_archivo_como_recurso(ruta: str) -> str:
    """
    Obtiene el contenido de un archivo como recurso MCP.
    
    Analogía Java:
    @GetMapping("/archivo/{ruta}")
    public String obtenerArchivo(@PathVariable String ruta) { ... }
    """
    ruta_absoluta = Path(ruta).resolve()
    
    if not str(ruta_absoluta).startswith(str(DIRECTORIO_BASE)):
        return "ERROR: Ruta fuera del directorio permitido"
    
    if not ruta_absoluta.exists():
        return f"ERROR: El archivo no existe: {ruta}"
    
    with open(ruta_absoluta, 'r', encoding='utf-8') as f:
        return f.read()


@mcp.resource("metadatos://{ruta}")
def obtener_metadatos(ruta: str) -> str:
    """
    Obtiene metadatos de un archivo (tamaño, fecha, tipo).
    
    Analogía Java:
    @GetMapping("/metadatos/{ruta}")
    public Metadatos obtenerMetadatos(@PathVariable String ruta) { ... }
    """
    ruta_absoluta = Path(ruta).resolve()
    
    if not ruta_absoluta.exists():
        return json.dumps({"error": "Archivo no encontrado"})
    
    stat = ruta_absoluta.stat()
    
    metadatos = {
        "nombre": ruta_absoluta.name,
        "tamano_bytes": stat.st_size,
        "fecha_modificacion": stat.st_mtime,
        "es_archivo": ruta_absoluta.is_file(),
        "es_directorio": ruta_absoluta.is_dir(),
        "extension": ruta_absoluta.suffix
    }
    
    return json.dumps(metadatos, indent=2, ensure_ascii=False)


# ============================================================================
# PROMPTS (Plantillas reutilizables)
# Analogía Java: Clases con métodos que devuelven strings formateados
# ============================================================================

@mcp.prompt()
def analizar_codigo(codigo: str) -> str:
    """
    Plantilla para analizar código y detectar problemas.
    
    Analogía Java:
    public String generarPromptAnalisis(String codigo) {
        return "Analiza el siguiente código...";
    }
    """
    return f"""
    Eres un experto en revisión de código. Analiza el siguiente código
    y detecta:
    
    1. Vulnerabilidades de seguridad
    2. Deuda técnica
    3. Violaciones de mejores prácticas
    4. Problemas de rendimiento
    
    Código a analizar:
    ```
    {codigo}
    ```
    
    Devuelve un informe estructurado en Markdown con:
    - Resumen ejecutivo
    - Problemas detectados (con severidad)
    - Recomendaciones de mejora
    """


@mcp.prompt()
def resumir_archivo(contenido: str, nombre_archivo: str) -> str:
    """
    Plantilla para resumir un archivo.
    
    Analogía Java:
    public String generarPromptResumen(String contenido, String nombre) { ... }
    """
    return f"""
    Resume el siguiente archivo en español:
    
    Archivo: {nombre_archivo}
    
    Contenido:
    {contenido[:2000]}  # Limitar a 2000 caracteres
    
    Incluye:
    - Propósito del archivo
    - Funciones principales
    - Dependencias
    """


# ============================================================================
# PUNTO DE ENTRADA
# Analogía Java: main() con SpringApplication.run()
# ============================================================================

if __name__ == "__main__":
    # Iniciar servidor MCP (analogía: SpringApplication.run())
    mcp.run()
```

### Paso 3: Ejecutar el servidor

```bash
# Crear directorio de prueba
mkdir -p /tmp/mcp-files

# Crear archivo de prueba
echo "public class HolaMundo { public static void main(String[] args) { System.out.println(\"Hola\"); } }" > /tmp/mcp-files/HolaMundo.java

# Ejecutar servidor MCP
python modulo04/servidor_mcp_archivos.py
```

### Paso 4: Cliente MCP en Python

```python
# labs/python-ai-lab/modulo04/cliente_mcp.py
"""
Cliente MCP que se conecta al servidor.
Analogía Java: RestTemplate o WebClient para consumir APIs
"""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    # Configurar parámetros del servidor (analogía: URL del servidor)
    server_params = StdioServerParameters(
        command="python",
        args=["modulo04/servidor_mcp_archivos.py"]
    )
    
    # Conectar al servidor (analogía: RestTemplate.exchange())
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Inicializar sesión (analogía: handshake)
            await session.initialize()
            
            # Listar tools disponibles (analogía: descubrir endpoints)
            tools = await session.list_tools()
            print("Tools disponibles:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # Listar resources disponibles
            resources = await session.list_resources()
            print("\nResources disponibles:")
            for resource in resources.resources:
                print(f"  - {resource.uri}: {resource.name}")
            
            # Listar prompts disponibles
            prompts = await session.list_prompts()
            print("\nPrompts disponibles:")
            for prompt in prompts.prompts:
                print(f"  - {prompt.name}: {prompt.description}")
            
            # Llamar a una tool (analogía: invocar un método remoto)
            resultado = await session.call_tool(
                "leer_archivo",
                {"ruta": "/tmp/mcp-files/HolaMundo.java"}
            )
            print(f"\nResultado de leer_archivo:\n{resultado.content[0].text}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔗 Conectando MCP desde Java (Spring AI)

Spring AI tiene soporte experimental para MCP. Aquí un ejemplo conceptual:

```java
// En labs/java-spring-ai/
@Component
public class ClienteMCP {

    // Analogía Java: Cliente que se conecta a un servidor MCP
    public String conectarServidorMCP() {
        // En producción, usar Spring AI MCP Client
        // Este es un ejemplo conceptual
        
        String servidorUrl = "http://localhost:8000/mcp";
        
        // Conectar al servidor MCP
        // Listar tools disponibles
        // Invocar tools desde el LLM
        
        return "Conectado al servidor MCP";
    }
}
```

---

## 📊 Comparación: Spring AI @Tool vs MCP

| Característica | Spring AI @Tool | MCP |
|----------------|-----------------|-----|
| Definición | Anotación Java | Protocolo estándar |
| Interoperabilidad | Solo Java/Spring AI | Cualquier lenguaje |
| Descubrimiento | Manual | Automático |
| Seguridad | En el código Java | En el servidor MCP |
| Recursos | No nativos | Sí (Resources) |
| Prompts | No nativos | Sí (Prompts) |

---

## 📝 Checklist de Cierre

- [ ] Entendido qué es MCP y por qué es importante
- [ ] Comprendido la arquitectura Cliente-Servidor MCP
- [ ] Diferenciado Tools, Resources y Prompts
- [ ] Creado servidor MCP en Python con 3 tools, 2 resources y 2 prompts
- [ ] Ejecutado el servidor MCP localmente
- [ ] Creado cliente MCP en Python para probar la conexión
- [ ] Entendido cómo MCP se compara con Spring AI @Tool

---

## 📚 Recursos de Apoyo

- **MCP Oficial:** https://modelcontextprotocol.io
- **HolaMundo:** Tutorial de MCP con Python
- **MoureDev:** Curso de Model Context Protocol
- **Spring AI MCP:** Documentación de integración

---

## 🎓 Próxima Lección

**04 - Seguridad y Guardrails en Agentes** - Protección contra prompt injection y control de permisos

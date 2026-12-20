"""
Servidor MCP para el Agente Auditor de Código.
================================================

Analogía con Java:
- @mcp.tool()  ≈  @Tool (Spring AI)       -> Acciones que el LLM puede ejecutar
- @mcp.resource() ≈ @GetMapping           -> Datos que el LLM puede leer (GET)
- @mcp.prompt()  ≈ Método que devuelve String -> Plantillas de prompt reutilizables
- mcp.run()      ≈ SpringApplication.run() -> Punto de entrada de la aplicación

Conexión estándar: lee OPENAI_BASE_URL, OPENAI_API_KEY y OPENAI_MODEL
desde variables de entorno (valores por defecto: localhost:31415/v1, local-key, auto).
"""

from pathlib import Path
from dotenv import load_dotenv

from mcp.server.fastmcp import FastMCP
import os
import re
import json

# Cargar variables de entorno desde la raíz del proyecto
project_root = Path(__file__).parent.parent.parent
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

# ============================================================================
# CONFIGURACIÓN (analogía: application.properties / application.yml)
# ============================================================================

# Directorio base permitido para lectura de archivos (seguridad)
# En Java esto vendría de @Value("${directorio.base}") o application.yml
DIRECTORIO_BASE = Path(os.getenv("DIRECTORIO_BASE", "/tmp/lab-auditor")).resolve()

# Crear servidor MCP (analogía: @SpringBootApplication)
mcp = FastMCP("auditor-codigo")

# ============================================================================
# TOOLS (Acciones que el LLM puede ejecutar)
# Analogía Java: Métodos con @Tool + @ToolParam
# ============================================================================

@mcp.tool()
def leer_archivo(ruta: str) -> str:
    """
    Lee el contenido de un archivo de forma controlada.

    Analogía Java:
    @Tool("Lee un archivo de texto")
    public String leerArchivo(
        @ToolParam(description = "Ruta absoluta del archivo") String ruta
    ) { ... }
    """
    # Validar ruta (evitar path traversal - analogía: validación de seguridad en Java)
    ruta_absoluta = Path(ruta).resolve()

    if not str(ruta_absoluta).startswith(str(DIRECTORIO_BASE)):
        return "ERROR: Ruta fuera del directorio permitido"

    # Verificar que el archivo existe
    if not ruta_absoluta.exists():
        return f"ERROR: El archivo no existe: {ruta}"

    # Verificar que es un archivo (no directorio)
    if not ruta_absoluta.is_file():
        return f"ERROR: La ruta no es un archivo: {ruta}"

    # Validar permisos de lectura
    if not os.access(ruta_absoluta, os.R_OK):
        return "ERROR: Sin permisos de lectura"

    # Leer y sanitizar contenido (eliminar credenciales hardcodeadas)
    try:
        with open(ruta_absoluta, 'r', encoding='utf-8') as f:
            contenido = f.read()

        # Sanitizar credenciales (analogía: SanitizadorSalida en Java)
        contenido = re.sub(
            r'(?i)password\s*[:=]\s*["\'][^"\']+["\']',
            'password: [OCULTO]',
            contenido
        )
        contenido = re.sub(
            r'(?i)api[_-]?key\s*[:=]\s*["\'][^"\']+["\']',
            'api_key: [OCULTO]',
            contenido
        )
        contenido = re.sub(
            r'(?i)secret\s*[:=]\s*["\'][^"\']+["\']',
            'secret: [OCULTO]',
            contenido
        )

        return contenido
    except PermissionError:
        return "ERROR: Permiso denegado al leer el archivo"
    except Exception as e:
        return f"ERROR: {str(e)}"


@mcp.tool()
def listar_archivos_java(directorio: str) -> str:
    """
    Lista todos los archivos Java en un directorio de forma recursiva.

    Analogía Java:
    @Tool("Lista archivos Java en un directorio")
    public List<String> listarArchivosJava(
        @ToolParam(description = "Ruta del directorio") String directorio
    ) { ... }
    """
    ruta_absoluta = Path(directorio).resolve()

    if not str(ruta_absoluta).startswith(str(DIRECTORIO_BASE)):
        return "ERROR: Ruta fuera del directorio permitido"

    if not ruta_absoluta.exists():
        return f"ERROR: El directorio no existe: {directorio}"

    if not ruta_absoluta.is_dir():
        return f"ERROR: La ruta no es un directorio: {directorio}"

    archivos = []
    for item in ruta_absoluta.rglob("*.java"):
        if item.is_file():
            archivos.append(str(item))

    return "\n".join(archivos) if archivos else "No se encontraron archivos Java"


@mcp.tool()
def detectar_vulnerabilidades(contenido: str) -> str:
    """
    Detecta vulnerabilidades de seguridad en código Java.

    Analogía Java:
    @Tool("Detecta vulnerabilidades en código Java")
    public String detectarVulnerabilidades(String contenido) { ... }
    """
    vulnerabilidades = []

    # 1. Contraseñas hardcodeadas
    if re.search(r'(?i)password\s*[:=]\s*["\'][^"\']+["\']', contenido):
        vulnerabilidades.append("🔴 CRÍTICO: Contraseña hardcodeada detectada")

    # 2. API keys hardcodeadas
    if re.search(r'(?i)api[_-]?key\s*[:=]\s*["\'][^"\']+["\']', contenido):
        vulnerabilidades.append("🔴 CRÍTICO: API key hardcodeada detectada")

    # 3. SQL Injection potencial por concatenación de strings
    if re.search(r'String\s+\w+\s*=\s*["\'].*\+.*["\']', contenido):
        vulnerabilidades.append("🟠 ALTO: Posible SQL Injection por concatenación de strings")

    # 4. System.out.println con datos sensibles
    if re.search(r'System\.out\.println\s*\(.*password.*\)', contenido, re.IGNORECASE):
        vulnerabilidades.append("🟡 MEDIO: Impresión de datos sensibles en consola")

    # 5. Uso de javax.servlet (obsoleto, usar jakarta.servlet en Java EE 9+)
    if re.search(r'javax\.servlet\.', contenido):
        vulnerabilidades.append("🟡 MEDIO: Uso de javax.servlet (obsoleto, migrar a jakarta.servlet)")

    if not vulnerabilidades:
        return "✅ No se detectaron vulnerabilidades de seguridad"

    return "\n".join(vulnerabilidades)


@mcp.tool()
def detectar_deuda_tecnica(contenido: str) -> str:
    """
    Detecta deuda técnica en código Java.

    Analogía Java:
    @Tool("Detecta deuda técnica en código Java")
    public String detectarDeudaTecnica(String contenido) { ... }
    """
    deuda = []

    lineas = contenido.split('\n')

    # 1. Archivo muy largo (más de 100 líneas)
    if len(lineas) > 100:
        deuda.append(f"🟡 MEDIO: Archivo con {len(lineas)} líneas (posiblemente demasiado largo)")

    # 2. Comentarios TODO pendientes
    todos = re.findall(r'//\s*TODO.*', contenido)
    if todos:
        deuda.append(f"🟡 MEDIO: {len(todos)} comentarios TODO pendientes")

    # 3. Código comentado innecesario (más de 10 líneas comentadas sin TODO)
    lineas_comentadas = [
        l for l in lineas
        if l.strip().startswith('//') and 'TODO' not in l
    ]
    if len(lineas_comentadas) > 10:
        deuda.append(f"🟢 BAJO: {len(lineas_comentadas)} líneas de código comentado")

    # 4. Magic numbers (números literales de 3+ dígitos)
    if re.search(r'=\s*\d{3,}', contenido):
        deuda.append("🟢 BAJO: Posibles magic numbers detectados (usar constantes nombradas)")

    if not deuda:
        return "✅ No se detectó deuda técnica significativa"

    return "\n".join(deuda)


@mcp.tool()
def generar_informe_markdown(
    nombre_archivo: str,
    vulnerabilidades: str,
    deuda_tecnica: str,
    puntuacion: int
) -> str:
    """
    Genera un informe estructurado en Markdown.

    Analogía Java:
    @Tool("Genera informe en Markdown")
    public String generarInformeMarkdown(
        String nombreArchivo,
        String vulnerabilidades,
        String deudaTecnica,
        int puntuacion
    ) { ... }
    """
    informe = f"""# Informe de Auditoría: {nombre_archivo}

## Resumen
Archivo analizado: {nombre_archivo}
Puntuación de seguridad: {puntuacion}/10

## Vulnerabilidades de Seguridad
{vulnerabilidades}

## Deuda Técnica
{deuda_tecnica}

## Recomendaciones
1. Revisar y corregir vulnerabilidades CRÍTICAS e ALTAS
2. Eliminar código comentado innecesario
3. Resolver comentarios TODO pendientes
4. Reemplazar magic numbers por constantes nombradas

---
*Informe generado por Agente Auditor MCP*
"""
    return informe


# ============================================================================
# RESOURCES (Datos que el LLM puede leer)
# Analogía Java: Endpoints GET (@GetMapping) que devuelven datos
# ============================================================================

@mcp.resource("metadatos://{ruta}")
def obtener_metadatos(ruta: str) -> str:
    """
    Obtiene metadatos de un archivo (tamaño, tipo, etc.).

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
        "es_archivo": ruta_absoluta.is_file(),
        "es_directorio": ruta_absoluta.is_dir(),
        "extension": ruta_absoluta.suffix
    }

    return json.dumps(metadatos, indent=2, ensure_ascii=False)


# ============================================================================
# PROMPTS (Plantillas reutilizables)
# Analogía Java: Métodos que devuelven strings formateados para el LLM
# ============================================================================

@mcp.prompt()
def plantilla_auditoria(codigo: str, nombre_archivo: str) -> str:
    """
    Plantilla para auditar código Java.

    Analogía Java:
    public String generarPromptAuditoria(
        String codigo,
        String nombreArchivo
    ) { ... }
    """
    return f"""
    Eres un experto en auditoría de código Java. Analiza el siguiente archivo
    y detecta vulnerabilidades de seguridad y deuda técnica.

    Archivo: {nombre_archivo}

    Código:
    ```
    {codigo}
    ```

    Devuelve:
    1. Lista de vulnerabilidades con severidad (CRÍTICO, ALTO, MEDIO, BAJO)
    2. Lista de deuda técnica detectada
    3. Puntuación del 1 al 10
    4. Recomendaciones de mejora
    """


@mcp.prompt()
def plantilla_resumen_archivo(contenido: str, nombre_archivo: str) -> str:
    """
    Plantilla para resumir un archivo.

    Analogía Java:
    public String generarPromptResumen(String contenido, String nombreArchivo) { ... }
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
# Analogía Java: main() con SpringApplication.run(Clase.class, args)
# ============================================================================

if __name__ == "__main__":
    # Iniciar servidor MCP (analogía: SpringApplication.run())
    mcp.run()

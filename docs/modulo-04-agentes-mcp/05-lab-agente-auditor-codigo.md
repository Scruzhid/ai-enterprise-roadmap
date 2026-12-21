# 05 - Lab: Agente Auditor de Código

**Duración estimada:** 30 minutos
**Nivel:** Intermedio

---

## 🎯 Objetivos

- Crear un agente técnico capaz de inspeccionar archivos de un proyecto
- Detectar deuda técnica y vulnerabilidades
- Generar un informe estructurado en Markdown
- Implementar en Java (Spring AI) y Python (MCP)

---

## 📚 Resumen del Laboratorio

Este lab combina todo lo aprendido en el Módulo 4:

| Lección | Concepto | Aplicación en el Lab |
|---------|----------|---------------------|
| 01 | Arquitectura de agentes | Patrón ReAct con límite de iteraciones |
| 02 | Tool Calling en Java | Herramienta `@Tool` para leer archivos |
| 03 | MCP | Servidor MCP en Python para operaciones de archivos |
| 04 | Seguridad y guardrails | Sanitización, permisos y observabilidad |

---

## 🛠️ Parte 1: Laboratorio en Java (Spring AI)

### Ubicación: `labs/java-spring-ai/`

### Paso 1: Agregar dependencias al `pom.xml`

```xml
<!-- Spring AI -->
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-model-openai</artifactId>
</dependency>

<!-- Lombok -->
<dependency>
    <groupId>org.projectlombok</groupId>
    <artifactId>lombok</artifactId>
    <optional>true</optional>
</dependency>
```

### Paso 2: Configurar `application.properties`

```properties
# Configuración de FreeLLMAPI
spring.ai.openai.base-url=http://localhost:31415/v1
spring.ai.openai.api-key=local-key
spring.ai.openai.chat.model=auto

# Configuración de la aplicación
server.port=8080
```

### Paso 3: Crear el servicio de auditoría con @Tool

```java
package com.example.lab.modulo04;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.chat.client.ToolCallback;
import org.springframework.stereotype.Component;
import org.springframework.ai.annotation.Tool;
import org.springframework.ai.annotation.ToolParam;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Collectors;

@Component
public class ServicioAuditorAgente {

    private final ChatClient chatClient;
    private static final int MAX_ITERACIONES = 5;

    public ServicioAuditorAgente(ChatModel chatModel) {
        this.chatClient = ChatClient.builder(chatModel)
            .defaultSystem("""
                Eres un agente auditor de código Java experto.
                Tu objetivo es inspeccionar archivos de un proyecto,
                detectar deuda técnica y vulnerabilidades de seguridad,
                y generar un informe estructurado en Markdown.
                
                Reglas de seguridad:
                - Solo lee archivos dentro del directorio permitido
                - Nunca reveles credenciales ni secretos
                - Sanitiza todo el contenido antes de procesarlo
                """)
            .defaultTools(new HerramientaLecturaArchivos())
            .build();
    }

    public String auditarProyecto(String rutaProyecto) {
        Path directorio = Path.of(rutaProyecto);

        if (!Files.exists(directorio)) {
            return "ERROR: El directorio no existe: " + rutaProyecto;
        }

        // Encontrar archivos Java
        List<Path> archivosJava;
        try {
            archivosJava = Files.walk(directorio)
                .filter(p -> p.toString().endsWith(".java"))
                .filter(Files::isRegularFile)
                .collect(Collectors.toList());
        } catch (Exception e) {
            return "ERROR: No se pudo recorrer el directorio: " + e.getMessage();
        }

        if (archivosJava.isEmpty()) {
            return "No se encontraron archivos Java en: " + rutaProyecto;
        }

        // Auditar cada archivo
        StringBuilder informe = new StringBuilder();
        informe.append("# Informe de Auditoría de Código\n\n");
        informe.append("**Proyecto:** ").append(rutaProyecto).append("\n");
        informe.append("**Fecha:** ").append(java.time.LocalDate.now()).append("\n");
        informe.append("**Archivos analizados:** ").append(archivosJava.size()).append("\n\n");
        informe.append("---\n\n");

        for (Path archivo : archivosJava) {
            String resultado = auditarArchivo(archivo);
            informe.append(resultado).append("\n\n---\n\n");
        }

        return informe.toString();
    }

    private String auditarArchivo(Path archivo) {
        try {
            String contenido = Files.readString(archivo);

            // Sanitizar contenido (eliminar posibles credenciales)
            contenido = sanitizarContenido(contenido);

            String prompt = """
                Analiza este archivo Java y detecta:

                <<<INICIO_DATOS>>>
                %s
                <<<FIN_DATOS>>>

                Archivo: %s

                Devuelve un informe en Markdown con las siguientes secciones:
                1. Resumen del archivo
                2. Vulnerabilidades de seguridad (severidad: CRÍTICO, ALTO, MEDIO, BAJO)
                3. Deuda técnica detectada
                4. Recomendaciones de mejora
                5. Puntuación general (1-10)
                """.formatted(contenido, archivo.getFileName());

            return chatClient.prompt()
                .user(prompt)
                .call()
                .content();

        } catch (Exception e) {
            return "## Error analizando " + archivo.getFileName() + "\n\n" + e.getMessage();
        }
    }

    private String sanitizarContenido(String contenido) {
        // Eliminar posibles credenciales hardcodeadas
        String resultado = contenido
            .replaceAll("(?i)password\\s*[:=]\\s*[\"'][^\"']+[\"']", "password: [OCULTO]")
            .replaceAll("(?i)api[_-]?key\\s*[:=]\\s*[\"'][^\"']+[\"']", "api_key: [OCULTO]")
            .replaceAll("(?i)secret\\s*[:=]\\s*[\"'][^\"']+[\"']", "secret: [OCULTO]");

        return resultado;
    }

    // ========================================================================
    // HERRAMIENTA @Tool para lectura controlada de archivos
    // ========================================================================

    @Component
    public static class HerramientaLecturaArchivos {

        private static final Path DIRECTORIO_BASE = Path.of("/tmp/lab-auditor").toAbsolutePath();

        @Tool(description = "Lee el contenido de un archivo de texto de forma controlada")
        public String leerArchivo(
            @ToolParam(description = "Ruta absoluta del archivo a leer") String ruta
        ) {
            Path path = Path.of(ruta).toAbsolutePath();

            // Validar que está dentro del directorio base
            if (!path.startsWith(DIRECTORIO_BASE)) {
                return "ERROR: Ruta fuera del directorio permitido";
            }

            // Validar que el archivo existe
            if (!Files.exists(path)) {
                return "ERROR: El archivo no existe: " + ruta;
            }

            // Validar que es un archivo regular
            if (!Files.isRegularFile(path)) {
                return "ERROR: La ruta no es un archivo: " + ruta;
            }

            // Validar permisos de lectura
            if (!Files.isReadable(path)) {
                return "ERROR: Sin permisos de lectura";
            }

            try {
                return Files.readString(path);
            } catch (Exception e) {
                return "ERROR: " + e.getMessage();
            }
        }

        @Tool(description = "Lista los archivos Java en un directorio")
        public String listarArchivosJava(
            @ToolParam(description = "Ruta del directorio") String directorio
        ) {
            Path path = Path.of(directorio).toAbsolutePath();

            if (!path.startsWith(DIRECTORIO_BASE)) {
                return "ERROR: Ruta fuera del directorio permitido";
            }

            if (!Files.exists(path) || !Files.isDirectory(path)) {
                return "ERROR: Directorio no válido: " + directorio;
            }

            try {
                List<String> archivos = Files.walk(path)
                    .filter(p -> p.toString().endsWith(".java"))
                    .filter(Files::isRegularFile)
                    .map(Path::toString)
                    .collect(Collectors.toList());

                return String.join("\n", archivos);
            } catch (Exception e) {
                return "ERROR: " + e.getMessage();
            }
        }
    }
}
```

### Paso 4: Crear el controlador REST

```java
package com.example.lab.modulo04;

import org.springframework.web.bind.annotation.*;
import java.nio.file.Path;

@RestController
@RequestMapping("/api/lab/auditor")
public class ControladorAuditorLab {

    private final ServicioAuditorAgente servicio;

    public ControladorAuditorLab(ServicioAuditorAgente servicio) {
        this.servicio = servicio;
    }

    @PostMapping("/auditar")
    public String auditar(@RequestParam String ruta) {
        return servicio.auditarProyecto(ruta);
    }

    @GetMapping("/salud")
    public String salud() {
        return "Agente auditor operativo";
    }
}
```

### Paso 5: Ejecutar el laboratorio Java

```bash
# En labs/java-spring-ai/
mvn clean compile
mvn spring-boot:run

# Probar el endpoint
curl -X POST "http://localhost:8080/api/lab/auditor/auditar?ruta=/tmp/lab-auditor"
```

---

## 🐍 Parte 2: Laboratorio en Python (MCP)

### Ubicación: `labs/python-ai-lab/modulo04/`

### Paso 1: Crear el servidor MCP

```python
# labs/python-ai-lab/modulo04/servidor_mcp_auditor.py
"""
Servidor MCP para el Agente Auditor de Código.
Analogía con Java: Es como un @RestController con @Tool
"""

from mcp.server.fastmcp import FastMCP
from pathlib import Path
import os
import re
import json

# Crear servidor MCP (analogía: @SpringBootApplication)
mcp = FastMCP("auditor-codigo")

# Directorio base permitido (seguridad - analogía: application.properties)
DIRECTORIO_BASE = Path("/tmp/lab-auditor").resolve()

# ============================================================================
# TOOLS (Acciones que el LLM puede ejecutar)
# Analogía Java: Métodos con @Tool
# ============================================================================

@mcp.tool()
def leer_archivo(ruta: str) -> str:
    """
    Lee el contenido de un archivo de forma controlada.
    
    Analogía Java:
    @Tool(description = "Lee un archivo de texto")
    public String leerArchivo(String ruta) { ... }
    """
    # Validar ruta (evitar path traversal - analogía: validación de seguridad)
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
        
        # Sanitizar credenciales (analogía: SanitizadorSalida en Java)
        contenido = re.sub(r'(?i)password\s*[:=]\s*["\'][^"\']+["\']', 'password: [OCULTO]', contenido)
        contenido = re.sub(r'(?i)api[_-]?key\s*[:=]\s*["\'][^"\']+["\']', 'api_key: [OCULTO]', contenido)
        contenido = re.sub(r'(?i)secret\s*[:=]\s*["\'][^"\']+["\']', 'secret: [OCULTO]', contenido)
        
        return contenido
    except PermissionError:
        return "ERROR: Permiso denegado al leer el archivo"
    except Exception as e:
        return f"ERROR: {str(e)}"


@mcp.tool()
def listar_archivos_java(directorio: str) -> str:
    """
    Lista todos los archivos Java en un directorio.
    
    Analogía Java:
    @Tool(description = "Lista archivos Java en un directorio")
    public List<String> listarArchivosJava(String directorio) { ... }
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
    @Tool(description = "Detecta vulnerabilidades en código Java")
    public String detectarVulnerabilidades(String contenido) { ... }
    """
    vulnerabilidades = []
    
    # 1. Contraseñas hardcodeadas
    if re.search(r'(?i)password\s*[:=]\s*["\'][^"\']+["\']', contenido):
        vulnerabilidades.append("🔴 CRÍTICO: Contraseña hardcodeada detectada")
    
    # 2. API keys hardcodeadas
    if re.search(r'(?i)api[_-]?key\s*[:=]\s*["\'][^"\']+["\']', contenido):
        vulnerabilidades.append("🔴 CRÍTICO: API key hardcodeada detectada")
    
    # 3. SQL Injection potencial
    if re.search(r'String\s+query\s*=\s*["\'].*\+.*["\']', contenido):
        vulnerabilidades.append("🟠 ALTO: Posible SQL Injection por concatenación de strings")
    
    # 4. System.out.println con datos sensibles
    if re.search(r'System\.out\.println\s*\(.*password.*\)', contenido, re.IGNORECASE):
        vulnerabilidades.append("🟡 MEDIO: Impresión de datos sensibles en consola")
    
    # 5. Uso de clases obsoletas
    if re.search(r'javax\.servlet\.HttpServlet', contenido):
        vulnerabilidades.append("🟡 MEDIO: Uso de javax.servlet (obsoleto, usar jakarta.servlet)")
    
    if not vulnerabilidades:
        return "✅ No se detectaron vulnerabilidades de seguridad"
    
    return "\n".join(vulnerabilidades)


@mcp.tool()
def detectar_deuda_tecnica(contenido: str) -> str:
    """
    Detecta deuda técnica en código Java.
    
    Analogía Java:
    @Tool(description = "Detecta deuda técnica en código Java")
    public String detectarDeudaTecnica(String contenido) { ... }
    """
    deuda = []
    
    # 1. Métodos muy largos (más de 50 líneas - aproximado)
    lineas = contenido.split('\n')
    if len(lineas) > 100:
        deuda.append(f"🟡 MEDIO: Archivo con {len(lineas)} líneas (posiblemente demasiado largo)")
    
    # 2. Comentarios TODO
    todos = re.findall(r'//\s*TODO.*', contenido)
    if todos:
        deuda.append(f"🟡 MEDIO: {len(todos)} comentarios TODO pendientes")
    
    # 3. Código comentado
    lineas_comentadas = [l for l in lineas if l.strip().startswith('//') and 'TODO' not in l]
    if len(lineas_comentadas) > 10:
        deuda.append(f"🟢 BAJO: {len(lineas_comentadas)} líneas de código comentado")
    
    # 4. Magic numbers
    if re.search(r'=\s*\d{3,}', contenido):
        deuda.append("🟢 BAJO: Posibles magic numbers detectados")
    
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
    @Tool(description = "Genera informe en Markdown")
    public String generarInformeMarkdown(...) { ... }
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
# Analogía Java: Endpoints GET
# ============================================================================

@mcp.resource("metadatos://{ruta}")
def obtener_metadatos(ruta: str) -> str:
    """
    Obtiene metadatos de un archivo.
    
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
        "extension": ruta_absoluta.suffix
    }
    
    return json.dumps(metadatos, indent=2, ensure_ascii=False)


# ============================================================================
# PROMPTS (Plantillas reutilizables)
# Analogía Java: Métodos que devuelven strings formateados
# ============================================================================

@mcp.prompt()
def plantilla_auditoria(codigo: str, nombre_archivo: str) -> str:
    """
    Plantilla para auditar código Java.
    
    Analogía Java:
    public String generarPromptAuditoria(String codigo, String nombre) { ... }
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
    1. Lista de vulnerabilidades con severidad
    2. Lista de deuda técnica
    3. Puntuación del 1 al 10
    4. Recomendaciones de mejora
    """


# ============================================================================
# PUNTO DE ENTRADA
# Analogía Java: main() con SpringApplication.run()
# ============================================================================

if __name__ == "__main__":
    mcp.run()
```

### Paso 2: Crear el cliente MCP

```python
# labs/python-ai-lab/modulo04/cliente_mcp_auditor.py
"""
Cliente MCP para el Agente Auditor de Código.
Analogía Java: RestTemplate o WebClient para consumir APIs
"""

import asyncio
import os
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Directorio de prueba (analogía: application.properties)
DIRECTORIO_PRUEBA = Path("/tmp/lab-auditor")

async def main():
    # Configurar parámetros del servidor (analogía: URL del servidor)
    server_params = StdioServerParameters(
        command="python",
        args=["modulo04/servidor_mcp_auditor.py"]
    )
    
    # Conectar al servidor (analogía: RestTemplate.exchange())
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Inicializar sesión (analogía: handshake)
            await session.initialize()
            
            # Listar tools disponibles (analogía: descubrir endpoints)
            tools = await session.list_tools()
            print("🔧 Tools disponibles:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # Crear archivo de prueba
            DIRECTORIO_PRUEBA.mkdir(parents=True, exist_ok=True)
            archivo_prueba = DIRECTORIO_PRUEBA / "Ejemplo.java"
            archivo_prueba.write_text('''public class Ejemplo {
    private String password = "123456";
    
    public void login() {
        String query = "SELECT * FROM users WHERE name = '" + nombre + "'";
        System.out.println("Password: " + password);
    }
}''', encoding='utf-8')
            
            # Leer archivo usando la tool (analogía: invocar @Tool)
            print("\n📖 Leyendo archivo...")
            resultado = await session.call_tool(
                "leer_archivo",
                {"ruta": str(archivo_prueba)}
            )
            print(f"Contenido:\n{resultado.content[0].text[:200]}...")
            
            # Detectar vulnerabilidades
            print("\n🔍 Detectando vulnerabilidades...")
            vulns = await session.call_tool(
                "detectar_vulnerabilidades",
                {"contenido": archivo_prueba.read_text(encoding='utf-8')}
            )
            print(f"Vulnerabilidades:\n{vulns.content[0].text}")
            
            # Detectar deuda técnica
            print("\n📊 Detectando deuda técnica...")
            deuda = await session.call_tool(
                "detectar_deuda_tecnica",
                {"contenido": archivo_prueba.read_text(encoding='utf-8')}
            )
            print(f"Deuda técnica:\n{deuda.content[0].text}")
            
            # Generar informe
            print("\n📄 Generando informe Markdown...")
            informe = await session.call_tool(
                "generar_informe_markdown",
                {
                    "nombre_archivo": "Ejemplo.java",
                    "vulnerabilidades": vulns.content[0].text,
                    "deuda_tecnica": deuda.content[0].text,
                    "puntuacion": 4
                }
            )
            print(f"\nInforme generado:\n{informe.content[0].text}")
            
            print("\n✅ Lab completado exitosamente")

if __name__ == "__main__":
    asyncio.run(main())
```

### Paso 3: Ejecutar el laboratorio Python

```bash
# En labs/python-ai-lab/
source venv/bin/activate

# Instalar dependencias MCP
pip install mcp[cli]

# Crear directorio de prueba
mkdir -p /tmp/lab-auditor

# Ejecutar el cliente MCP
python modulo04/cliente_mcp_auditor.py
```

---

## 📊 Comparación: Java vs Python

| Aspecto | Java (Spring AI) | Python (MCP) |
|---------|-----------------|--------------|
| Definición de herramientas | `@Tool` annotation | `@mcp.tool()` decorator |
| Validación de parámetros | `@ToolParam` | Type hints + validación manual |
| Seguridad | En el código Java | En el servidor MCP |
| Sanitización | Regex en Java | `re.sub()` en Python |
| Observabilidad | Servicio propio | Logs del servidor |
| Ejecución | `mvn spring-boot:run` | `python servidor.py` |

---

## ✅ Checklist de Cierre

- [ ] Creado servicio de auditoría en Java con `@Tool`
- [ ] Implementado control de rutas y sanitización en Java
- [ ] Creado servidor MCP en Python con tools, resources y prompts
- [ ] Implementado detección de vulnerabilidades y deuda técnica
- [ ] Generado informe estructurado en Markdown
- [ ] Ejecutado ambos laboratorios localmente
- [ ] Verificado que el agente detecta problemas de seguridad

---

## 📚 Recursos de Apoyo

- **HolaMundo:** Tutorial de Spring AI Function Calling
- **MoureDev:** Curso de MCP con Python
- **Spring AI Docs:** https://docs.spring.io/spring-ai/reference/
- **MCP Docs:** https://modelcontextprotocol.io

---

## 🎉 Módulo 4 Completado

Has aprendido:
1. ✅ Arquitectura de agentes autónomos (ReAct, Plan-and-Execute, Reflection)
2. ✅ Tool Calling avanzado en Java con Spring AI
3. ✅ Model Context Protocol (MCP) en Python
4. ✅ Seguridad y guardrails en agentes
5. ✅ Lab: Agente auditor de código en Java y Python

**Siguiente:** Módulo 5 - Proyecto Final (Asistente documental y auditoría para portales)

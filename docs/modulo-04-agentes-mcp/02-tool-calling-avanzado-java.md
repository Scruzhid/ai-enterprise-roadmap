# 02 - Tool Calling Avanzado en Java

**Duración estimada:** 30 minutos
**Nivel:** Intermedio

---

## 🎯 Objetivos

- Diseñar herramientas seguras y tipadas en Java con Spring AI
- Manejar errores hacia el LLM para autocorrección
- Validar parámetros de herramientas
- Implementar herramientas con contexto de seguridad

---

## 📚 Teoría: Tool Calling en Spring AI

### 2.1 Concepto Básico

El **Tool Calling** permite que el LLM decida qué herramienta invocar:

```java
// Definir una herramienta
@Component
public class HerramientaCalculadora {

    @Tool(description = "Suma dos números enteros")
    public int sumar(int a, int b) {
        return a + b;
    }

    @Tool(description = "Resta dos números enteros")
    public int restar(int a, int b) {
        return a - b;
    }
}

// Usar en ChatClient
ChatClient chatClient = ChatClient.builder(chatModel)
    .defaultTools(herramientaCalculadora)
    .build();

String respuesta = chatClient.prompt()
    .user("¿Cuánto es 15 + 27?")
    .call()
    .content();
// El LLM decide invocar sumar(15, 27) y devuelve "42"
```

---

### 2.2 Herramientas Seguras y Tipadas

#### Validación de Parámetros

```java
@Component
public class HerramientaAuditoria {

    @Tool(description = "Analiza un archivo Java y detecta problemas")
    public String analizarArchivo(
        @ToolParam(description = "Ruta absoluta del archivo") String ruta,
        @ToolParam(description = "Nivel de severidad mínimo") String nivelMinimo
    ) {
        // Validar ruta
        if (!ruta.endsWith(".java")) {
            return "ERROR: El archivo debe ser .java";
        }

        // Validar nivel de severidad
        if (!List.of("CRÍTICO", "ALTO", "MEDIO", "BAJO").contains(nivelMinimo)) {
            return "ERROR: Nivel de severidad inválido. Use: CRÍTICO, ALTO, MEDIO, BAJO";
        }

        // Validar que el archivo existe
        Path path = Path.of(ruta);
        if (!Files.exists(path)) {
            return "ERROR: El archivo no existe en la ruta especificada";
        }

        // Validar que es un archivo (no directorio)
        if (!Files.isRegularFile(path)) {
            return "ERROR: La ruta especificada no es un archivo";
        }

        // Validar permisos de lectura
        if (!Files.isReadable(path)) {
            return "ERROR: No tienes permisos de lectura para este archivo";
        }

        // Ejecutar análisis
        return ejecutarAnalisis(path, nivelMinimo);
    }

    private String ejecutarAnalisis(Path path, String nivelMinimo) {
        try {
            String contenido = Files.readString(path);
            // Lógica de análisis...
            return "Análisis completado para: " + path.getFileName();
        } catch (SecurityException e) {
            return "ERROR: Permiso denegado al leer el archivo";
        } catch (IOException e) {
            return "ERROR: Error al leer el archivo: " + e.getMessage();
        }
    }
}
```

**Analogía con Java:**
- `@ToolParam` = anotación de validación (como `@NotNull`, `@Size`)
- Validaciones = `if` statements que lanzan excepciones
- Excepciones = mensajes de error para el LLM

---

### 2.3 Manejo de Errores para Autocorrección

#### Estrategia 1: Mensajes de Error Claros

```java
@Component
public class HerramientaBaseDeDatos {

    @Tool(description = "Busca usuarios por email")
    public Usuario buscarUsuarioPorEmail(String email) {
        try {
            Usuario usuario = repositorio.findByEmail(email);
            if (usuario == null) {
                return null; // El LLM debe manejar null
            }
            return usuario;
        } catch (IllegalArgumentException e) {
            return new Usuario(
                null,
                "ERROR: " + e.getMessage(),
                null,
                null
            );
        } catch (Exception e) {
            return new Usuario(
                null,
                "ERROR: Error interno al buscar usuario: " + e.getMessage(),
                null,
                null
            );
        }
    }
}

// Definir DTO para errores
public record Usuario(
    String id,
    String nombre,
    String email,
    String error
) {}
```

#### Estrategia 2: Prompt de Autocorrección

```java
@Component
public class AgenteReAct {

    private static final String SYSTEM_PROMPT = """
        Eres un agente autónomo que usa herramientas.
        Si una herramienta devuelve un error, analiza el error y
        intenta corregir tu solicitud antes de volver a llamar.
        """;

    public String ejecutar(String objetivo) {
        String estado = objetivo;
        int iteracion = 0;

        while (iteracion < MAX_ITERACIONES) {
            String thought = chatClient.prompt()
                .system(SYSTEM_PROMPT)
                .user("Estado: " + estado)
                .call()
                .content();

            String accion = extraerAccion(thought);

            if (accion.equals("FIN")) {
                return "Tarea completada";
            }

            String resultado = ejecutarAccion(accion);

            // Si hay error, el LLM debe corregir
            if (resultado.contains("ERROR")) {
                estado = "Error detectado: " + resultado + "\nIntenta corregir tu solicitud";
            } else {
                estado = resultado;
            }

            iteracion++;
        }

        return "Límite de iteraciones alcanzado";
    }
}
```

---

### 2.4 Herramientas con Contexto de Seguridad

#### Control de Acceso

```java
@Component
public class HerramientaSegura {

    private final Map<String, List<String>> permisosUsuario = new HashMap<>();

    public HerramientaSegura() {
        // Inicializar permisos
        permisosUsuario.put("usuario1", List.of("leer_archivos", "analizar_codigo"));
        permisosUsuario.put("usuario2", List.of("leer_archivos"));
    }

    @Tool(description = "Lee un archivo de texto")
    public String leerArchivo(
        @ToolParam(description = "Ruta del archivo") String ruta,
        @ToolParam(description = "Usuario que solicita la acción") String usuario
    ) {
        // Verificar permisos
        if (!tienePermiso(usuario, "leer_archivos")) {
            return "ERROR: Permiso denegado. El usuario no tiene permiso para leer archivos.";
        }

        // Verificar ruta segura (no salir del directorio base)
        Path rutaAbsoluta = Path.of(ruta).toAbsolutePath();
        Path directorioBase = Path.of("/ruta/base").toAbsolutePath();

        if (!rutaAbsoluta.startsWith(directorioBase)) {
            return "ERROR: Ruta fuera del directorio permitido";
        }

        // Ejecutar lectura
        try {
            return Files.readString(rutaAbsoluta);
        } catch (IOException e) {
            return "ERROR: No se pudo leer el archivo: " + e.getMessage();
        }
    }

    private boolean tienePermiso(String usuario, String permiso) {
        return permisosUsuario.getOrDefault(usuario, List.of())
            .contains(permiso);
    }
}
```

#### Sanitización de Entradas

```java
@Component
public class HerramientaSanitizada {

    @Tool(description = "Ejecuta una búsqueda en logs")
    public List<String> buscarEnLogs(
        @ToolParam(description = "Término a buscar") String termino,
        @ToolParam(description = "Directorio de logs") String directorio
    ) {
        // Sanitizar termino (evitar inyección SQL/Regex)
        String terminoSanitizado = termino.replaceAll("[^a-zA-Z0-9\\s]", "");

        // Sanitizar directorio (evitar path traversal)
        Path directorioSanitizado = Path.of(directorio).normalize();

        // Verificar que está dentro del directorio permitido
        Path directorioBase = Path.of("/logs/base").toAbsolutePath();
        if (!directorioSanitizado.startsWith(directorioBase)) {
            return List.of("ERROR: Directorio fuera de los límites permitidos");
        }

        // Ejecutar búsqueda
        try {
            return Files.walk(directorioSanitizado)
                .filter(p -> p.toString().endsWith(".log"))
                .flatMap(p -> {
                    try {
                        return Files.lines(p)
                            .filter(line -> line.toLowerCase().contains(terminoSanitizado.toLowerCase()))
                            .limit(10); // Limitar resultados
                    } catch (IOException e) {
                        return Stream.empty();
                    }
                })
                .toList();
        } catch (IOException e) {
            return List.of("ERROR: Error al buscar en logs: " + e.getMessage());
        }
    }
}
```

---

## 🛠️ Ejercicio Práctico: Herramienta de Auditoría de Seguridad

### Objetivo
Crear una herramienta que:
1. Valide parámetros de entrada
2. Maneje errores de forma segura
3. Sanitice entradas para evitar inyecciones
4. Devuelva mensajes claros para el LLM

### Paso 1: Crear la herramienta

```java
package com.example.agentes;

import org.springframework.stereotype.Component;
import java.nio.file.*;
import java.util.List;
import java.util.stream.Collectors;

@Component
public class HerramientaAuditoriaSeguridad {

    @Tool(description = "Analiza un archivo Java para detectar vulnerabilidades de seguridad")
    public String analizarSeguridad(
        @ToolParam(description = "Ruta absoluta del archivo Java") String ruta,
        @ToolParam(description = "Usuario que solicita la auditoría") String usuario
    ) {
        // 1. Validar permisos
        if (!tienePermiso(usuario, "auditar_seguridad")) {
            return "ERROR: Permiso denegado. El usuario no tiene permiso para auditar seguridad.";
        }

        // 2. Validar extensión
        if (!ruta.endsWith(".java")) {
            return "ERROR: El archivo debe ser .java";
        }

        // 3. Validar ruta
        Path path = Path.of(ruta);
        if (!Files.exists(path)) {
            return "ERROR: El archivo no existe";
        }

        if (!Files.isRegularFile(path)) {
            return "ERROR: La ruta no es un archivo";
        }

        // 4. Validar permisos de lectura
        if (!Files.isReadable(path)) {
            return "ERROR: No tienes permisos de lectura";
        }

        // 5. Sanitizar ruta (evitar path traversal)
        Path rutaAbsoluta = path.toAbsolutePath();
        Path directorioBase = Path.of("/proyectos/base").toAbsolutePath();

        if (!rutaAbsoluta.startsWith(directorioBase)) {
            return "ERROR: Ruta fuera del directorio permitido";
        }

        // 6. Ejecutar análisis
        try {
            String contenido = Files.readString(rutaAbsoluta);
            return ejecutarAnalisis(contenido);
        } catch (SecurityException e) {
            return "ERROR: Permiso denegado al leer el archivo";
        } catch (IOException e) {
            return "ERROR: Error al leer el archivo: " + e.getMessage();
        }
    }

    private boolean tienePermiso(String usuario, String permiso) {
        // En producción, esto vendría de una base de datos
        return List.of("admin", "auditor").contains(usuario);
    }

    private String ejecutarAnalisis(String contenido) {
        // Detectar patrones de vulnerabilidad
        List<String> vulnerabilidades = new ArrayList<>();

        // 1. Hardcoding de credenciales
        if (contenido.matches(".*password\\s*=\\s*\"[^\"]+\".*")) {
            vulnerabilidades.add("HARDCODED_CREDENTIALS: Contraseña hardcodeada detectada");
        }

        // 2. SQL Injection
        if (contenido.matches(".*String\\s+query\\s*=\\s*\".*\".*")) {
            vulnerabilidades.add("SQL_INJECTION: Query SQL hardcodeada detectada");
        }

        // 3. Exposición de información sensible
        if (contenido.matches(".*System\\.out\\.println\\s*\\(\".*password.*\"\\).*")) {
            vulnerabilidades.add("INFO_LEAK: Impresión de contraseña en consola");
        }

        // 4. Dependencias obsoletas
        if (contenido.contains("org.apache.commons:commons-dbcp2:1.4")) {
            vulnerabilidades.add("OUTDATED_DEPENDENCY: Dependencia obsoleta detectada");
        }

        if (vulnerabilidades.isEmpty()) {
            return "✅ El archivo no contiene vulnerabilidades de seguridad conocidas.";
        }

        return "⚠️ Vulnerabilidades detectadas:\n" +
               String.join("\n", vulnerabilidades);
    }
}
```

### Paso 2: Crear servicio para probar la herramienta

```java
package com.example.agentes;

import org.springframework.stereotype.Service;
import java.nio.file.Path;

@Service
public class ServicioPruebaHerramientas {

    private final HerramientaAuditoriaSeguridad herramienta;

    public ServicioPruebaHerramientas(HerramientaAuditoriaSeguridad herramienta) {
        this.herramienta = herramienta;
    }

    public String probarValidaciones() {
        StringBuilder resultado = new StringBuilder();

        // Test 1: Ruta inválida
        resultado.append("Test 1 - Ruta inválida:\n");
        resultado.append(herramienta.analizarSeguridad("/ruta/inexistente.java", "admin"));
        resultado.append("\n\n");

        // Test 2: Ruta fuera del directorio base
        resultado.append("Test 2 - Ruta fuera del directorio base:\n");
        resultado.append(herramienta.analizarSeguridad("/etc/passwd.java", "admin"));
        resultado.append("\n\n");

        // Test 3: Usuario sin permisos
        resultado.append("Test 3 - Usuario sin permisos:\n");
        resultado.append(herramienta.analizarSeguridad("/proyectos/base/test.java", "usuario"));
        resultado.append("\n\n");

        // Test 4: Archivo válido
        resultado.append("Test 4 - Archivo válido:\n");
        resultado.append(herramienta.analizarSeguridad("/proyectos/base/test.java", "admin"));

        return resultado.toString();
    }
}
```

### Paso 3: Crear controlador de prueba

```java
package com.example.agentes;

import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/herramientas")
public class ControladorHerramientas {

    private final ServicioPruebaHerramientas servicio;

    public ControladorHerramientas(ServicioPruebaHerramientas servicio) {
        this.servicio = servicio;
    }

    @GetMapping("/probar-validaciones")
    public String probarValidaciones() {
        return servicio.probarValidaciones();
    }

    @PostMapping("/auditar")
    public String auditar(
        @RequestParam String ruta,
        @RequestParam String usuario
    ) {
        return herramienta.analizarSeguridad(ruta, usuario);
    }
}
```

---

## 📊 Checklist de Cierre

- [ ] Entendido cómo Spring AI maneja Tool Calling
- [ ] Creado herramientas con validación de parámetros
- [ ] Implementado manejo de errores para autocorrección
- [ ] Creado herramientas con contexto de seguridad
- [ ] Sanitizado entradas para evitar inyecciones
- [ ] Probado la herramienta con casos de error

---

## 📚 Recursos de Apoyo

- **HolaMundo:** Guía de seguridad en Tool Calling
- **MoureDev:** Curso de seguridad en APIs con IA
- **Spring AI Docs:** [Function Calling](https://docs.spring.io/spring-ai/reference/api/chatclient.html#function-calling)

---

## 🎓 Próxima Lección

**03 - Model Context Protocol (MCP)** - El estándar de interoperabilidad en IA

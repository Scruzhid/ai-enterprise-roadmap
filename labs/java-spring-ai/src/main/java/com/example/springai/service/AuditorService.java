package com.example.springai.service;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.ai.tool.annotation.ToolParam;
import org.springframework.stereotype.Service;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Collectors;

/**
 * Servicio agéntico para auditoría de código Java.
 *
 * Utiliza Spring AI @Tool para exponer operaciones de lectura de archivos
 * de forma controlada y segura al LLM.
 *
 * Conexión estándar: lee OPENAI_BASE_URL, OPENAI_API_KEY y OPENAI_MODEL
 * desde application.yml (valores por defecto: localhost:3001/v1, local-key, auto).
 */
@Service
public class AuditorService {

    private final ChatClient chatClient;

    // Directorio base permitido para lectura de archivos (seguridad)
    private static final Path DIRECTORIO_BASE = Path.of("/tmp/lab-auditor").toAbsolutePath();

    // Límite de iteraciones para prevenir bucles infinitos en el agente
    private static final int MAX_ITERACIONES = 5;

    public AuditorService(ChatModel chatModel) {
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
                - Si una herramienta devuelve error, corrige tu solicitud
                """)
            .defaultTools(new HerramientaLecturaArchivos())
            .build();
    }

    /**
     * Audita un proyecto completo buscando archivos Java y generando un informe.
     */
    public String auditarProyecto(String rutaProyecto) {
        Path directorio = Path.of(rutaProyecto);

        if (!Files.exists(directorio)) {
            return "ERROR: El directorio no existe: " + rutaProyecto;
        }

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
        return contenido
            .replaceAll("(?i)password\\s*[:=]\\s*[\"'][^\"']+[\"']", "password: [OCULTO]")
            .replaceAll("(?i)api[_-]?key\\s*[:=]\\s*[\"'][^\"']+[\"']", "api_key: [OCULTO]")
            .replaceAll("(?i)secret\\s*[:=]\\s*[\"'][^\"']+[\"']", "secret: [OCULTO]");
    }

    /**
     * Herramienta @Tool para lectura controlada de archivos.
     * El LLM puede invocar esta herramienta para leer archivos de forma segura.
     */
    public static class HerramientaLecturaArchivos {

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

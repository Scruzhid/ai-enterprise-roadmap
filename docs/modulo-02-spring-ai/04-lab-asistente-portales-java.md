# 2.4 Lab: Asistente de Soporte para Portales (Liferay)

**Duración estimada:** 30 minutos

## Objetivos
- Integrar todo lo aprendido: ChatClient, Memoria y Tool Calling
- Crear un microservicio REST de soporte para un portal institucional
- Clasificar incidencias y consultar estado de trámites
- Devolver respuestas estructuradas (JSON)

## Ejercicio Práctico

### Paso 1: Definir el Modelo de Datos
Crea `src/main/java/com/example/springai/model/Incidencia.java`:

```java
package com.example.springai.model;

public record Incidencia(String id, String categoria, String descripcion, String prioridad, String estado) {}
```

### Paso 2: Crear el Servicio de Soporte
Crea `src/main/java/com/example/springai/service/SoporteService.java`:

```java
package com.example.springai.service;

import com.example.springai.model.Incidencia;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.chat.memory.InMemoryChatMemory;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.ai.tool.annotation.ToolParam;
import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class SoporteService {

    private final ChatClient.Builder chatClientBuilder;
    private final ChatMemory chatMemory;
    private final Map<String, Incidencia> incidencias = new ConcurrentHashMap<>();

    public SoporteService(ChatClient.Builder chatClientBuilder) {
        this.chatClientBuilder = chatClientBuilder;
        this.chatMemory = new InMemoryChatMemory();
        
        // Datos iniciales
        incidencias.put("INC-001", new Incidencia("INC-001", "Acceso", "No puedo entrar al portal", "Alta", "Abierto"));
        incidencias.put("INC-002", new Incidencia("INC-002", "Trámite", "Error en solicitud de beca", "Media", "En proceso"));
    }

    @Tool(description = "Consulta el estado de una incidencia")
    public Incidencia consultarIncidencia(@ToolParam(description = "ID de la incidencia") String id) {
        return incidencias.get(id);
    }

    @Tool(description = "Clasifica una incidencia según su descripción")
    public String clasificarIncidencia(@ToolParam(description = "Descripción") String desc) {
        if (desc.contains("acceso") || desc.contains("login")) return "Acceso";
        if (desc.contains("beca") || desc.contains("trámite")) return "Trámite";
        return "General";
    }

    public String procesarConsulta(String sessionId, String mensaje) {
        ChatClient chatClient = chatClientBuilder.build();
        
        return chatClient.prompt()
            .system("Eres un asistente de soporte para un portal institucional. " +
                    "Ayuda a los usuarios a consultar sus incidencias y clasificarlas. " +
                    "Usa las herramientas disponibles.")
            .user(mensaje)
            .functions("consultarIncidencia", "clasificarIncidencia")
            .call()
            .content();
    }
}
```

### Paso 3: Crear el Controlador REST
Crea `src/main/java/com/example/springai/controller/SoporteController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.SoporteService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/soporte")
public class SoporteController {

    private final SoporteService soporteService;

    public SoporteController(SoporteService soporteService) {
        this.soporteService = soporteService;
    }

    @PostMapping("/consulta")
    public String consulta(@RequestParam String sessionId, @RequestBody String mensaje) {
        return soporteService.procesarConsulta(sessionId, mensaje);
    }
}
```

### Paso 4: Ejecutar y Probar
```bash
# Ejecutar la aplicación
mvn spring-boot:run

# Probar consulta de estado
curl -X POST "http://localhost:8080/api/soporte/consulta?sessionId=1" \
     -H "Content-Type: application/json" \
     -d "Consulta el estado de la incidencia INC-001"

# Probar clasificación
curl -X POST "http://localhost:8080/api/soporte/consulta?sessionId=1" \
     -H "Content-Type: application/json" \
     -d "Tengo problemas con mi solicitud de beca, ¿cómo lo clasificas?"
```

## Checklist de Cierre
- [ ] He integrado ChatClient, Memoria y Tools
- [ ] He creado un microservicio de soporte funcional
- [ ] He probado la clasificación y consulta de incidencias
- [ ] El asistente responde correctamente a consultas de usuarios
- [ ] El código está listo para ser integrado en un portal Liferay

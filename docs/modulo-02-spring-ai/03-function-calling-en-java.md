# 2.3 Function Calling en Java con Spring AI

**Duración estimada:** 25 minutos

## Objetivos
- Implementar `@Tool` para exponer métodos Java como herramientas
- Configurar `FunctionCallback` para consultas a APIs REST internas
- Crear herramientas seguras para servicios de negocio
- Integrar tool calling con ChatClient para consultas estructuradas

## Teoría Directa

### @Tool: Anotación para Métodos Java
Spring AI permite anotar métodos Java como herramientas accesibles por el LLM:

```java
@Tool(description = "Obtiene información de un usuario por ID")
public User getUserById(@ToolParam(description = "ID del usuario") String userId) {
    // Lógica de negocio
    return userRepository.findById(userId);
}
```

### FunctionCallback: Callbacks Personalizados
Para consultas a APIs REST o servicios externos:

```java
FunctionCallback weatherCallback = FunctionCallback.builder()
    .function("getWeather", WeatherRequest.class, this::getWeather)
    .build();
```

## Ejercicio Práctico

### Paso 1: Crear Servicios de Negocio
Crea `src/main/java/com/example/springai/service/PortalService.java`:

```java
package com.example.springai.service;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.ai.chat.prompt.PromptTemplate;
import org.springframework.ai.model.function.FunctionCallback;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.ai.tool.annotation.ToolParam;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class PortalService {

    // Simulación de base de datos de usuarios
    private final Map<String, User> users = new ConcurrentHashMap<>();
    private final Map<String, Ticket> tickets = new ConcurrentHashMap<>();

    public PortalService() {
        // Inicializar datos de prueba
        users.put("user1", new User("user1", "Ana García", "ana@empresa.com"));
        users.put("user2", new User("user2", "Juan Pérez", "juan@empresa.com"));
        
        tickets.put("ticket1", new Ticket("ticket1", "Problema de acceso", "user1", "Abierto"));
        tickets.put("ticket2", new Ticket("ticket2", "Error en formulario", "user2", "Cerrado"));
    }

    // Herramienta: Obtener usuario por ID
    @Tool(description = "Obtiene información de un usuario por su ID")
    public User getUserById(@ToolParam(description = "ID del usuario") String userId) {
        return users.get(userId);
    }

    // Herramienta: Obtener ticket por ID
    @Tool(description = "Obtiene información de un ticket de soporte por su ID")
    public Ticket getTicketById(@ToolParam(description = "ID del ticket") String ticketId) {
        return tickets.get(ticketId);
    }

    // Herramienta: Crear nuevo ticket
    @Tool(description = "Crea un nuevo ticket de soporte")
    public Ticket createTicket(
        @ToolParam(description = "ID del ticket") String ticketId,
        @ToolParam(description = "Descripción del problema") String description,
        @ToolParam(description = "ID del usuario") String userId
    ) {
        Ticket ticket = new Ticket(ticketId, description, userId, "Abierto");
        tickets.put(ticketId, ticket);
        return ticket;
    }

    // Herramienta: Actualizar estado del ticket
    @Tool(description = "Actualiza el estado de un ticket")
    public Ticket updateTicketStatus(
        @ToolParam(description = "ID del ticket") String ticketId,
        @ToolParam(description = "Nuevo estado") String status
    ) {
        Ticket ticket = tickets.get(ticketId);
        if (ticket != null) {
            ticket.setStatus(status);
            tickets.put(ticketId, ticket);
        }
        return ticket;
    }

    // Herramienta: Listar tickets por usuario
    @Tool(description = "Lista todos los tickets de un usuario")
    public List<Ticket> getTicketsByUser(@ToolParam(description = "ID del usuario") String userId) {
        return tickets.values().stream()
            .filter(ticket -> ticket.getUserId().equals(userId))
            .toList();
    }

    // Herramienta: Obtener estadísticas del portal
    @Tool(description = "Obtiene estadísticas del portal de soporte")
    public PortalStats getPortalStats() {
        int totalUsers = users.size();
        int totalTickets = tickets.size();
        int openTickets = (int) tickets.values().stream()
            .filter(ticket -> ticket.getStatus().equals("Abierto"))
            .count();
        
        return new PortalStats(totalUsers, totalTickets, openTickets);
    }

    // Callback para consulta externa (simulada)
    public FunctionCallback getWeatherCallback() {
        return FunctionCallback.builder()
            .function("getWeather", WeatherRequest.class, this::getWeather)
            .description("Obtiene información meteorológica actual")
            .build();
    }

    private WeatherResponse getWeather(WeatherRequest request) {
        // Simulación de llamada a API meteorológica
        return new WeatherResponse(
            request.getCity(),
            "25°C",
            "Soleado",
            "Humedad: 60%"
        );
    }
}

// Clases de datos
record User(String id, String name, String email) {}
record Ticket(String id, String description, String userId, String status) {}
record PortalStats(int totalUsers, int totalTickets, int openTickets) {}
record WeatherRequest(String city) {}
record WeatherResponse(String city, String temperature, String condition, String details) {}
```

### Paso 2: Crear Servicio con Tool Calling
Crea `src/main/java/com/example/springai/service/ToolCallingService.java`:

```java
package com.example.springai.service;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.ai.chat.prompt.PromptTemplate;
import org.springframework.ai.model.function.FunctionCallback;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;

@Service
public class ToolCallingService {

    private final ChatClient.Builder chatClientBuilder;
    private final PortalService portalService;

    @Autowired
    public ToolCallingService(ChatClient.Builder chatClientBuilder, PortalService portalService) {
        this.chatClientBuilder = chatClientBuilder;
        this.portalService = portalService;
    }

    // Chat con tool calling básico
    public String chatWithTools(String userMessage) {
        ChatClient chatClient = chatClientBuilder.build();
        
        return chatClient.prompt()
            .system("Eres un asistente de soporte técnico del portal. Usa las herramientas disponibles para responder preguntas.")
            .user(userMessage)
            .functions("getUserById", "getTicketById", "getPortalStats")
            .call()
            .content();
    }

    // Chat con múltiples herramientas
    public String chatWithMultipleTools(String userMessage) {
        ChatClient chatClient = chatClientBuilder.build();
        
        return chatClient.prompt()
            .system("Eres un asistente de soporte técnico. Usa las herramientas disponibles para responder preguntas sobre usuarios, tickets y estadísticas.")
            .user(userMessage)
            .functions("getUserById", "getTicketById", "getTicketsByUser", "getPortalStats")
            .call()
            .content();
    }

    // Chat con callback externo
    public String chatWithCallback(String userMessage) {
        ChatClient chatClient = chatClientBuilder.build();
        
        return chatClient.prompt()
            .system("Eres un asistente que puede obtener información meteorológica.")
            .user(userMessage)
            .functionCallbacks(List.of(portalService.getWeatherCallback()))
            .call()
            .content();
    }

    // Chat con creación de tickets
    public String chatWithTicketCreation(String userMessage) {
        ChatClient chatClient = chatClientBuilder.build();
        
        return chatClient.prompt()
            .system("Eres un asistente de soporte técnico. Puedes crear tickets y actualizar su estado.")
            .user(userMessage)
            .functions("createTicket", "updateTicketStatus", "getTicketById")
            .call()
            .content();
    }

    // Chat con plantilla parametrizada y tools
    public String chatWithTemplateAndTools(String userMessage, String context) {
        ChatClient chatClient = chatClientBuilder.build();
        
        PromptTemplate template = new PromptTemplate(
            "Eres un asistente de soporte técnico para {context}. " +
            "Usa las herramientas disponibles para responder: {userMessage}",
            Map.of("context", context, "userMessage", userMessage)
        );
        
        Prompt prompt = template.create();
        
        return chatClient.prompt(prompt)
            .functions("getUserById", "getTicketById", "getPortalStats")
            .call()
            .content();
    }
}
```

### Paso 3: Crear Controlador REST
Crea `src/main/java/com/example/springai/controller/ToolController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.ToolCallingService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/tools")
public class ToolController {

    private final ToolCallingService toolCallingService;

    public ToolController(ToolCallingService toolCallingService) {
        this.toolCallingService = toolCallingService;
    }

    @GetMapping("/chat")
    public String chatWithTools(@RequestParam String message) {
        return toolCallingService.chatWithTools(message);
    }

    @GetMapping("/multiple-tools")
    public String chatWithMultipleTools(@RequestParam String message) {
        return toolCallingService.chatWithMultipleTools(message);
    }

    @GetMapping("/weather")
    public String chatWithCallback(@RequestParam String message) {
        return toolCallingService.chatWithCallback(message);
    }

    @GetMapping("/tickets")
    public String chatWithTicketCreation(@RequestParam String message) {
        return toolCallingService.chatWithTicketCreation(message);
    }

    @GetMapping("/template")
    public String chatWithTemplateAndTools(
        @RequestParam String message,
        @RequestParam(defaultValue = "Portal Liferay") String context
    ) {
        return toolCallingService.chatWithTemplateAndTools(message, context);
    }
}
```

### Paso 4: Crear Controlador de Pruebas
Crea `src/main/java/com/example/springai/controller/ToolTestController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.ToolCallingService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/test/tools")
public class ToolTestController {

    private final ToolCallingService toolCallingService;

    public ToolTestController(ToolCallingService toolCallingService) {
        this.toolCallingService = toolCallingService;
    }

    @GetMapping("/user-info")
    public String testUserInfo() {
        return """
            Prueba de getUserById:
            %s
            """.formatted(toolCallingService.chatWithTools(
            "Obtén información del usuario user1"
        ));
    }

    @GetMapping("/ticket-info")
    public String testTicketInfo() {
        return """
            Prueba de getTicketById:
            %s
            """.formatted(toolCallingService.chatWithTools(
            "Obtén información del ticket ticket1"
        ));
    }

    @GetMapping("/stats")
    public String testStats() {
        return """
            Prueba de getPortalStats:
            %s
            """.formatted(toolCallingService.chatWithTools(
            "¿Cuáles son las estadísticas del portal?"
        ));
    }

    @GetMapping("/weather")
    public String testWeather() {
        return """
            Prueba de getWeather:
            %s
            """.formatted(toolCallingService.chatWithCallback(
            "¿Cuál es el clima en Madrid?"
        ));
    }

    @GetMapping("/create-ticket")
    public String testCreateTicket() {
        return """
            Prueba de createTicket:
            %s
            """.formatted(toolCallingService.chatWithTicketCreation(
            "Crea un ticket con ID ticket3 para el usuario user1 con descripción 'Problema de conexión'"
        ));
    }

    @GetMapping("/template")
    public String testTemplate() {
        return """
            Prueba con plantilla:
            %s
            """.formatted(toolCallingService.chatWithTemplateAndTools(
            "¿Cuál es el estado del ticket ticket1?",
            "Portal Liferay 7.4"
        ));
    }
}
```

### Paso 5: Ejecutar y Probar
```bash
# Ejecutar la aplicación
mvn spring-boot:run

# Probar los endpoints
curl "http://localhost:8080/api/test/tools/user-info"
curl "http://localhost:8080/api/test/tools/ticket-info"
curl "http://localhost:8080/api/test/tools/stats"
curl "http://localhost:8080/api/test/tools/weather"
curl "http://localhost:8080/api/test/tools/create-ticket"
curl "http://localhost:8080/api/test/tools/template"
```

## Recursos de Apoyo
- [Spring AI Documentation - Tool Calling](https://docs.spring.io/spring-ai/reference/api/toolcalling.html)
- [MoureDev - Spring Boot 3.4](https://mouredev.com/spring-boot-3.4)

## Checklist de Cierre
- [ ] Entiendo cómo funciona @Tool en Spring AI
- [ ] He implementado herramientas para servicios de negocio
- [ ] He creado callbacks para APIs externas
- [ ] He integrado tool calling con ChatClient
- [ ] Los endpoints responden correctamente con herramientas

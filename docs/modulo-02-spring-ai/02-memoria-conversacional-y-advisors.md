# 2.2 Memoria Conversacional y Advisors en Spring AI

**Duración estimada:** 25 minutos

## Objetivos
- Comprender cómo funciona `ChatMemory` en Spring AI
- Implementar memoria conversacional para mantener contexto
- Configurar Advisors (interceptores) para logging de tokens y persistencia
- Crear sesiones persistentes con almacenamiento en memoria

## Teoría Directa

### ChatMemory: Memoria Conversacional
Spring AI permite mantener el contexto de conversaciones:

```java
ChatMemory chatMemory = new InMemoryChatMemory();

chatMemory.add(new UserMessage("Mi nombre es Juan"));
chatMemory.add(new AssistantMessage("Hola Juan, ¿en qué puedo ayudarte?"));

List<Message> messages = chatMemory.get("session-id");
```

### Advisors: Interceptores de Peticiones
Los Advisors interceptan peticiones para agregar funcionalidad:

- **LoggingAdvisor**: Registra tokens consumidos
- **MessageChatMemoryAdvisor**: Persiste mensajes en memoria
- **FunctionCallingAdvisor**: Gestiona tool calling
- **RetryAdvisor**: Reintenta peticiones fallidas

## Ejercicio Práctico

### Paso 1: Configurar ChatMemory
Crea `src/main/java/com/example/springai/service/ChatMemoryService.java`:

```java
package com.example.springai.service;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.chat.memory.InMemoryChatMemory;
import org.springframework.ai.chat.messages.Message;
import org.springframework.ai.chat.messages.UserMessage;
import org.springframework.ai.chat.messages.AssistantMessage;
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class ChatMemoryService {

    private final ChatClient.Builder chatClientBuilder;
    private final ChatMemory chatMemory;

    public ChatMemoryService(ChatClient.Builder chatClientBuilder) {
        this.chatClientBuilder = chatClientBuilder;
        this.chatMemory = new InMemoryChatMemory();
    }

    // Conversación simple con memoria
    public String chatWithMemory(String sessionId, String userMessage) {
        ChatClient chatClient = chatClientBuilder.build();

        // Agregar mensaje del usuario
        chatMemory.add(sessionId, new UserMessage(userMessage));

        // Obtener historial
        List<Message> history = chatMemory.get(sessionId);

        // Crear respuesta
        ChatResponse response = chatClient.prompt()
            .messages(history)
            .call()
            .chatResponse();

        // Agregar respuesta del asistente
        chatMemory.add(sessionId, new AssistantMessage(
            response.getResult().getOutput().getContent()
        ));

        return response.getResult().getOutput().getContent();
    }

    // Conversación con múltiples turnos
    public String multiTurnChat(String sessionId, String question) {
        ChatClient chatClient = chatClientBuilder.build();

        // Primera pregunta
        chatMemory.add(sessionId, new UserMessage(question));
        ChatResponse response1 = chatClient.prompt()
            .messages(chatMemory.get(sessionId))
            .call()
            .chatResponse();
        chatMemory.add(sessionId, new AssistantMessage(
            response1.getResult().getOutput().getContent()
        ));

        // Segunda pregunta (contexto mantenido)
        String secondQuestion = "¿Qué te dije antes?";
        chatMemory.add(sessionId, new UserMessage(secondQuestion));
        ChatResponse response2 = chatClient.prompt()
            .messages(chatMemory.get(sessionId))
            .call()
            .chatResponse();
        chatMemory.add(sessionId, new AssistantMessage(
            response2.getResult().getOutput().getContent()
        ));

        return response2.getResult().getOutput().getContent();
    }

    // Obtener historial de una sesión
    public List<Message> getHistory(String sessionId) {
        return chatMemory.get(sessionId);
    }

    // Limpiar historial de una sesión
    public void clearHistory(String sessionId) {
        chatMemory.clear(sessionId);
    }

    // Conversación con múltiples usuarios
    public String multiUserChat(String sessionId, String userName, String message) {
        ChatClient chatClient = chatClientBuilder.build();

        // Agregar mensaje con nombre de usuario
        String formattedMessage = String.format("[%s] %s", userName, message);
        chatMemory.add(sessionId, new UserMessage(formattedMessage));

        // Obtener historial
        List<Message> history = chatMemory.get(sessionId);

        // Crear respuesta
        ChatResponse response = chatClient.prompt()
            .messages(history)
            .call()
            .chatResponse();

        // Agregar respuesta del asistente
        chatMemory.add(sessionId, new AssistantMessage(
            response.getResult().getOutput().getContent()
        ));

        return response.getResult().getOutput().getContent();
    }
}
```

### Paso 2: Crear Controlador con Memoria
Crea `src/main/java/com/example/springai/controller/ChatMemoryController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.ChatMemoryService;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/chat/memory")
public class ChatMemoryController {

    private final ChatMemoryService chatMemoryService;

    public ChatMemoryController(ChatMemoryService chatMemoryService) {
        this.chatMemoryService = chatMemoryService;
    }

    @PostMapping("/chat")
    public String chat(@RequestParam String sessionId,
                       @RequestParam String message) {
        return chatMemoryService.chatWithMemory(sessionId, message);
    }

    @PostMapping("/multi-turn")
    public String multiTurn(@RequestParam String sessionId,
                           @RequestParam String question) {
        return chatMemoryService.multiTurnChat(sessionId, question);
    }

    @GetMapping("/history/{sessionId}")
    public List<Map<String, String>> getHistory(@PathVariable String sessionId) {
        return chatMemoryService.getHistory(sessionId).stream()
            .map(msg -> Map.of(
                "role", msg.getMessageType().name(),
                "content", msg.getContent()
            ))
            .toList();
    }

    @DeleteMapping("/history/{sessionId}")
    public String clearHistory(@PathVariable String sessionId) {
        chatMemoryService.clearHistory(sessionId);
        return "Historial de sesión " + sessionId + " eliminado";
    }

    @PostMapping("/multi-user")
    public String multiUserChat(@RequestParam String sessionId,
                                @RequestParam String userName,
                                @RequestParam String message) {
        return chatMemoryService.multiUserChat(sessionId, userName, message);
    }
}
```

### Paso 3: Crear Controlador de Pruebas
Crea `src/main/java/com/example/springai/controller/MemoryTestController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.ChatMemoryService;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/test/memory")
public class MemoryTestController {

    private final ChatMemoryService chatMemoryService;

    public MemoryTestController(ChatMemoryService chatMemoryService) {
        this.chatMemoryService = chatMemoryService;
    }

    @GetMapping("/simple")
    public String testSimpleMemory() {
        String sessionId = "test-session-1";
        return """
            Conversación simple:
            %s
            """.formatted(chatMemoryService.chatWithMemory(sessionId, "Mi nombre es Ana"));
    }

    @GetMapping("/multi-turn")
    public String testMultiTurn() {
        String sessionId = "test-session-2";
        return """
            Conversación multi-turno:
            %s
            """.formatted(chatMemoryService.multiTurnChat(sessionId, "¿Cuál es la capital de Francia?"));
    }

    @GetMapping("/history")
    public String testHistory() {
        String sessionId = "test-session-3";
        chatMemoryService.chatWithMemory(sessionId, "Hola, soy Carlos");
        chatMemoryService.chatWithMemory(sessionId, "¿Cómo estás?");

        List<Map<String, String>> history = chatMemoryService.getHistory(sessionId);

        return """
            Historial de sesión %s:
            %s
            """.formatted(sessionId, history);
    }

    @GetMapping("/multi-user")
    public String testMultiUser() {
        String sessionId = "test-session-4";
        return """
            Conversación multi-usuario:
            %s
            """.formatted(chatMemoryService.multiUserChat(
            sessionId, "Ana", "Hola a todos"
        ));
    }

    @GetMapping("/clear")
    public String testClear() {
        String sessionId = "test-session-5";
        chatMemoryService.chatWithMemory(sessionId, "Mensaje 1");
        chatMemoryService.chatWithMemory(sessionId, "Mensaje 2");

        String result = chatMemoryService.clearHistory(sessionId);
        return result;
    }
}
```

### Paso 4: Ejecutar y Probar
```bash
# Ejecutar la aplicación
mvn spring-boot:run

# Probar los endpoints
curl -X POST "http://localhost:8080/api/chat/memory/chat?sessionId=test-1&message=Hola, mi nombre es Ana"
curl -X POST "http://localhost:8080/api/chat/memory/chat?sessionId=test-1&message=¿Cómo te llamas?"
curl "http://localhost:8080/api/chat/memory/history/test-1"
curl -X POST "http://localhost:8080/api/chat/memory/multi-turn?sessionId=test-2&question=¿Cuál es la capital de Francia?"
curl "http://localhost:8080/api/test/memory/history"
curl -X POST "http://localhost:8080/api/chat/memory/multi-user?sessionId=test-4&userName=Ana&message=Hola a todos"
curl "http://localhost:8080/api/test/memory/clear"
```

## Recursos de Apoyo
- [Spring AI Documentation - ChatMemory](https://docs.spring.io/spring-ai/reference/api/chatclient.html#chatclient.memory)
- [MoureDev - Spring Boot 3.4](https://mouredev.com/spring-boot-3.4)

## Checklist de Cierre
- [ ] Entiendo cómo funciona ChatMemory
- [ ] He implementado conversaciones con contexto
- [ ] He creado controladores para gestionar sesiones
- [ ] He probado múltiples turnos de conversación
- [ ] Los endpoints responden correctamente

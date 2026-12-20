# 2.1 ChatClient y Prompts en Spring AI

**Duración estimada:** 25 minutos

## Objetivos
- Comprender la API fluida de `ChatClient` en Spring AI
- Crear plantillas de prompts con `PromptTemplate`
- Usar roles (system, user, assistant) y parámetros en tiempo de ejecución
- Implementar prompts parametrizados para casos de uso empresariales

## Teoría Directa

### ChatClient: API Fluida
Spring AI proporciona `ChatClient` con una API fluida (fluent API) que permite encadenar llamadas de forma legible:

```java
chatClient.prompt()
    .system("Eres un asistente experto en Java y Spring AI.")
    .user("¿Qué es el ChatClient?")
    .call()
    .content();
```

### PromptTemplate: Plantillas Parametrizadas
`PromptTemplate` permite crear prompts reutilizables con placeholders:

```java
PromptTemplate template = new PromptTemplate(
    "Eres un {rol}. Tu objetivo es {objetivo}.",
    Map.of("rol", "desarrollador Java", "objetivo", "explicar conceptos técnicos")
);
Prompt prompt = template.create();
```

### Roles en Conversaciones
- **System**: Define el comportamiento y personalidad del asistente
- **User**: Las preguntas o instrucciones del usuario
- **Assistant**: Las respuestas del modelo (usado en conversaciones continuas)

## Ejercicio Práctico

### Paso 1: Configuración del Proyecto
Asegúrate de tener el proyecto Java Spring Boot configurado con FreeLLMAPI:

```bash
cd labs/java-spring-ai
mvn spring-boot:run
```

### Paso 2: Crear Servicio con ChatClient
Crea `src/main/java/com/example/springai/service/ChatService.java`:

```java
package com.example.springai.service;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.ai.chat.prompt.PromptTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.Map;

@Service
public class ChatService {

    private final ChatClient.Builder chatClientBuilder;

    public ChatService(ChatClient.Builder chatClientBuilder) {
        this.chatClientBuilder = chatClientBuilder;
    }

    // ChatClient simple
    public String simpleChat(String userMessage) {
        ChatClient chatClient = chatClientBuilder.build();
        return chatClient.prompt()
            .system("Eres un asistente experto en Java y Spring AI. Responde de forma concisa.")
            .user(userMessage)
            .call()
            .content();
    }

    // ChatClient con parámetros en tiempo de ejecución
    public String chatWithParameters(String userMessage, String systemRole) {
        ChatClient chatClient = chatClientBuilder.build();
        return chatClient.prompt()
            .system("Eres un {rol}. Responde de forma técnica y profesional.")
            .user(userMessage)
            .param("rol", systemRole)
            .call()
            .content();
    }

    // PromptTemplate parametrizado
    public String templateChat(String userMessage, String context) {
        ChatClient chatClient = chatClientBuilder.build();

        // Definir plantilla
        PromptTemplate template = new PromptTemplate(
            "Eres un asistente de soporte técnico. " +
            "Contexto: {context}. " +
            "Usuario pregunta: {userMessage}. " +
            "Responde de forma clara y concisa.",
            Map.of("context", context, "userMessage", userMessage)
        );

        Prompt prompt = template.create();
        return chatClient.prompt(prompt)
            .call()
            .content();
    }

    // ChatClient con múltiples mensajes
    public String multiMessageChat(String question) {
        ChatClient chatClient = chatClientBuilder.build();
        return chatClient.prompt()
            .system("Eres un experto en arquitectura de software.")
            .user("¿Cuáles son los beneficios de usar Spring AI?")
            .user(question)
            .call()
            .content();
    }
}
```

### Paso 3: Crear Controlador REST
Crea `src/main/java/com/example/springai/controller/ChatController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.ChatService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    private final ChatService chatService;

    public ChatController(ChatService chatService) {
        this.chatService = chatService;
    }

    @GetMapping("/simple")
    public String simpleChat(@RequestParam String message) {
        return chatService.simpleChat(message);
    }

    @GetMapping("/parameters")
    public String chatWithParameters(
        @RequestParam String message,
        @RequestParam(defaultValue = "desarrollador Java") String role
    ) {
        return chatService.chatWithParameters(message, role);
    }

    @GetMapping("/template")
    public String templateChat(
        @RequestParam String message,
        @RequestParam(defaultValue = "Portal Liferay") String context
    ) {
        return chatService.templateChat(message, context);
    }

    @GetMapping("/multi-message")
    public String multiMessageChat(@RequestParam String question) {
        return chatService.multiMessageChat(question);
    }
}
```

### Paso 4: Crear Controlador de Pruebas
Crea `src/main/java/com/example/springai/controller/TestController.java`:

```java
package com.example.springai.controller;

import com.example.springai.service.ChatService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/test")
public class TestController {

    private final ChatService chatService;

    public TestController(ChatService chatService) {
        this.chatService = chatService;
    }

    @GetMapping("/chat-client")
    public String testChatClient() {
        return """
            Prueba de ChatClient Simple:
            %s
            """.formatted(chatService.simpleChat("¿Qué es Spring AI?"));
    }

    @GetMapping("/parameters")
    public String testParameters() {
        return """
            Prueba con parámetros:
            %s
            """.formatted(chatService.chatWithParameters(
            "¿Cuál es la diferencia entre ChatClient y ChatModel?",
            "arquitecto de software"
        ));
    }

    @GetMapping("/template")
    public String testTemplate() {
        return """
            Prueba con PromptTemplate:
            %s
            """.formatted(chatService.templateChat(
            "¿Cómo puedo configurar FreeLLMAPI?",
            "Portal Liferay 7.4"
        ));
    }

    @GetMapping("/multi-message")
    public String testMultiMessage() {
        return """
            Prueba con múltiples mensajes:
            %s
            """.formatted(chatService.multiMessageChat("¿Cuándo debo usar streaming?"));
    }
}
```

### Paso 5: Ejecutar y Probar
```bash
# Ejecutar la aplicación
mvn spring-boot:run

# Probar los endpoints
curl "http://localhost:8080/api/test/chat-client"
curl "http://localhost:8080/api/test/parameters?message=¿Qué es ChatClient?"
curl "http://localhost:8080/api/test/template?message=¿Cómo configuro FreeLLMAPI?"
curl "http://localhost:8080/api/test/multi-message?question=¿Cuándo usar streaming?"
```

## Recursos de Apoyo
- [Spring AI Documentation - ChatClient](https://docs.spring.io/spring-ai/reference/api/chatclient.html)
- [MoureDev - Spring Boot 3.4](https://mouredev.com/spring-boot-3.4)

## Checklist de Cierre
- [ ] Entiendo la API fluida de ChatClient
- [ ] He creado prompts con parámetros en tiempo de ejecución
- [ ] He implementado PromptTemplate para prompts reutilizables
- [ ] He creado controladores REST para probar los servicios
- [ ] Los endpoints responden correctamente con FreeLLMAPI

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
}

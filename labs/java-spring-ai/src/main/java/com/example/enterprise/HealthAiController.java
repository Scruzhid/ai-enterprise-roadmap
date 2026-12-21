package com.example.enterprise;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/ai")
public class HealthAiController {

    private final ChatModel chatModel;

    public HealthAiController(ChatModel chatModel) {
        this.chatModel = chatModel;
    }

    @GetMapping("/ping")
    public String ping() {
        ChatClient chatClient = ChatClient.builder(chatModel).build();

        String response = chatClient.prompt()
                .user("Responde con un solo carácter: 'OK'")
                .call()
                .content();

        return "AI Integration: " + response;
    }
}

package com.example.llm;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.Objects;

@Service
public class BasicRequest {

    private final ChatClient chatClient;

    public BasicRequest(ChatClient.Builder chatClientBuilder) {
        this.chatClient = chatClientBuilder.build();
    }

    public String simpleRequest() {
        return chatClient.prompt()
            .system("Eres un experto en inteligencia artificial.")
            .user("Explica qué son los tokens en los LLMs en 3 puntos.")
            .call()
            .content();
    }

    public String streamingRequest() {
        return String.join("", Objects.requireNonNull(
            chatClient.prompt()
                .system("Explica conceptos de IA de forma clara.")
                .user("¿Qué es el fine-tuning?")
                .stream()
                .content()
                .collectList()
                .block()
        ));
    }
}
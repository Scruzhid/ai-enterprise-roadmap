package com.example.backendjava.service;

import com.example.backendjava.client.RagClient;
import com.example.backendjava.dto.RevisionRequest;
import com.example.backendjava.dto.RevisionResponse;
import com.example.backendjava.dto.Risk;
import com.example.backendjava.dto.RiskLevel;
import com.example.backendjava.dto.RiskCategory;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.messages.SystemMessage;
import org.springframework.ai.chat.messages.UserMessage;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class RevisorService {

    private final ChatClient chatClient;
    private final RagClient ragClient;

    public RevisionResponse revisarPullRequest(RevisionRequest request) {
        log.info("Revisando PR: {}", request.getPrId());
        
        // Obtener contexto de la documentación
        String contexto = ragClient.obtenerContexto(request.getPrId());
        
        // Construir prompt con contexto
        String prompt = construirPrompt(request, contexto);
        
        // Llamar al LLM
        RevisionResponse response = chatClient.prompt()
            .system(new SystemMessage("Eres un revisor técnico experto que analiza código y genera recomendaciones basadas en la documentación del repositorio. Devuelve siempre una respuesta estructurada."))
            .user(new UserMessage(prompt))
            .call()
            .entity(RevisionResponse.class);
        
        // Validar y estructurar la respuesta
        return estructurarRespuesta(response);
    }

    private String construirPrompt(RevisionRequest request, String contexto) {
        StringBuilder prompt = new StringBuilder();
        prompt.append("Revisa el siguiente código de un Pull Request:\n\n");
        
        // Agregar contexto de la documentación
        if (contexto != null && !contexto.isEmpty()) {
            prompt.append("Contexto de la documentación:\n");
            prompt.append(contexto);
            prompt.append("\n\n");
        }
        
        // Agregar código a revisar
        prompt.append("Código a revisar:\n");
        for (var file : request.getFiles()) {
            prompt.append("Archivo: ").append(file.getPath()).append("\n");
            prompt.append("```java\n").append(file.getContent()).append("\n```\n\n");
        }
        
        prompt.append("Genera una revisión técnica con:\n");
        prompt.append("1. Riesgos técnicos (categoría, nivel, descripción, recomendación)\n");
        prompt.append("2. Métricas de código (complejidad, duplicación, líneas de código)\n");
        prompt.append("3. Contexto relevante encontrado en la documentación\n");
        
        return prompt.toString();
    }

    private RevisionResponse estructurarRespuesta(RevisionResponse response) {
        // Validar y estructurar la respuesta del LLM
        if (response.getRisks() == null) {
            response.setRisks(List.of());
        }
        
        if (response.getMetrics() == null) {
            RevisionResponse.Metrics metrics = new RevisionResponse.Metrics();
            metrics.setComplexity(0.0);
            metrics.setDuplicacion(0.0);
            metrics.setLinesOfCode(0);
            response.setMetrics(metrics);
        }
        
        if (response.getContext() == null) {
            response.setContext(List.of());
        }
        
        return response;
    }
}
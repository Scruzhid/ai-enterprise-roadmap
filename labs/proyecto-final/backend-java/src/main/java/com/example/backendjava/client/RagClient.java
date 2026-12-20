package com.example.backendjava.client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

@FeignClient(name = "rag-client", url = "http://localhost:8000")
public interface RagClient {

    @GetMapping("/api/revisar-pr/{prId}/contexto")
    String obtenerContexto(@PathVariable String prId);
}
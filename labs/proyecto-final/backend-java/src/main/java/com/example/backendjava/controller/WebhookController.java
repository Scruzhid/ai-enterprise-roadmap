package com.example.backendjava.controller;

import com.example.backendjava.dto.RevisionRequest;
import com.example.backendjava.dto.RevisionResponse;
import com.example.backendjava.service.RevisorService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class WebhookController {

    private final RevisorService revisorService;

    @PostMapping("/revisar-pr")
    public ResponseEntity<RevisionResponse> revisarPr(@RequestBody RevisionRequest request) {
        RevisionResponse response = revisorService.revisarPullRequest(request);
        return ResponseEntity.ok(response);
    }

    @GetMapping("/revisar-pr/health")
    public ResponseEntity<String> health() {
        return ResponseEntity.ok("Backend Java - CodeLens AI está funcionando");
    }
}
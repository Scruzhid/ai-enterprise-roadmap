package com.example.backendjava.dto;

import lombok.Data;
import java.util.List;

@Data
public class RevisionResponse {
    private String prId;
    private String status;
    private List<Risk> risks;
    private Metrics metrics;
    private List<String> context;

    @Data
    public static class Metrics {
        private double complexity;
        private double duplicacion;
        private int linesOfCode;
    }
}

@Data
class Risk {
    private RiskLevel level;
    private RiskCategory category;
    private String description;
    private String recommendation;
}

enum RiskLevel {
    LOW, MEDIUM, HIGH, CRITICAL
}

enum RiskCategory {
    SECURITY, PERFORMANCE, MAINTAINABILITY, BEST_PRACTICES, DOCUMENTATION
}
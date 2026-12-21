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
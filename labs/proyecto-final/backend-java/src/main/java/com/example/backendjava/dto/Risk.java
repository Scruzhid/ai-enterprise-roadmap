package com.example.backendjava.dto;

import lombok.Data;

@Data
public class Risk {
    private RiskLevel level;
    private RiskCategory category;
    private String description;
    private String recommendation;
}

package com.example.backendjava.dto;

import lombok.Data;
import java.util.List;

@Data
public class RevisionRequest {
    private String prId;
    private String repoUrl;
    private String branch;
    private List<CodeFile> files;
}

@Data
class CodeFile {
    private String path;
    private String content;
}
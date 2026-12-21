package com.example.llm;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/ai")
public class BasicRequestController {

    private final BasicRequest basicRequest;

    public BasicRequestController(BasicRequest basicRequest) {
        this.basicRequest = basicRequest;
    }

    @GetMapping("/basic")
    public String basic() {
        return basicRequest.simpleRequest();
    }

    @GetMapping("/stream")
    public String stream() {
        return basicRequest.streamingRequest();
    }
}

package com.project.risk.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api")
@Tag(name = "Hello", description = "MS5 — AI Forest Risk Assessment")
public class HelloController {

    @GetMapping("/hello")
    @Operation(summary = "Hello World", description = "Point de test MS5 AI Risk Assessment")
    public Map<String, String> hello() {
        return Map.of("message", "Hello World from MS5 — AI Forest Risk Assessment!");
    }
}

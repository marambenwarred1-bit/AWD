package com.project.equipment.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api")
@Tag(name = "Hello", description = "MS4 — Equipment & Resource Management")
public class HelloController {

    @GetMapping("/hello")
    @Operation(summary = "Hello World", description = "Point de test MS4 Equipment & Resource")
    public Map<String, String> hello() {
        return Map.of("message", "Hello World from MS4 — Equipment & Resource Management!");
    }
}

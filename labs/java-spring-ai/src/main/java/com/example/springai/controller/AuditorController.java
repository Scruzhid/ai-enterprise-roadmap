package com.example.springai.controller;

import com.example.springai.service.AuditorService;
import org.springframework.web.bind.annotation.*;

/**
 * Controlador REST para el Agente Auditor de Código.
 *
 * Endpoints:
 *   POST /api/auditor/auditar?ruta=<ruta>  -> Audita un proyecto Java
 *   GET  /api/auditor/salud                -> Verifica que el agente está operativo
 */
@RestController
@RequestMapping("/api/auditor")
public class AuditorController {

    private final AuditorService servicio;

    public AuditorController(AuditorService servicio) {
        this.servicio = servicio;
    }

    @PostMapping("/auditar")
    public String auditar(@RequestParam String ruta) {
        return servicio.auditarProyecto(ruta);
    }

    @GetMapping("/salud")
    public String salud() {
        return "Agente auditor operativo";
    }
}

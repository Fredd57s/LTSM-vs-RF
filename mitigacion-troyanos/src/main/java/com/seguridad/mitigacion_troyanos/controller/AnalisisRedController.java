package com.seguridad.mitigacion_troyanos.controller;

import com.seguridad.mitigacion_troyanos.entity.LogRed;
import com.seguridad.mitigacion_troyanos.service.AnalisisRedService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/logs")
@CrossOrigin(origins = "*")
public class AnalisisRedController {

    @Autowired
    private AnalisisRedService analisisRedService;

    @PostMapping("/analizar")
    // AHORA RECIBIMOS EL JSON CRUDO (Map) PARA NO PERDER NINGUNA DE LAS 79 VARIABLES
    public ResponseEntity<LogRed> recibirLogYAnalizar(@RequestBody Map<String, Object> payloadBruto) {

        LogRed resultado = analisisRedService.procesarNuevoLog(payloadBruto);
        return ResponseEntity.ok(resultado);
    }
}
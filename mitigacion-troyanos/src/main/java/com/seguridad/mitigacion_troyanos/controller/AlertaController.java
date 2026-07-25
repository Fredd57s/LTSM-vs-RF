package com.seguridad.mitigacion_troyanos.controller;

import com.seguridad.mitigacion_troyanos.entity.Alerta;
import com.seguridad.mitigacion_troyanos.repository.AlertaRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/alertas")
@CrossOrigin(origins = "*")
public class AlertaController {

    @Autowired
    private AlertaRepository alertaRepository;

    @GetMapping
    public ResponseEntity<List<Alerta>> obtenerTodasLasAlertas() {
        return ResponseEntity.ok(alertaRepository.findAll());
    }

    // NUEVO: La acción proactiva de la Supervisión Experta
    // NUEVO: La acción proactiva de la Supervisión Experta
    @PutMapping("/mitigar/{id}")
    public ResponseEntity<?> mitigarAmenazaReal(@PathVariable Long id) {
        try {
            Alerta alerta = alertaRepository.findById(id)
                    .orElseThrow(() -> new RuntimeException("Alerta no encontrada en la BD"));

            // 1. Extraemos el PID (threadId) del proceso que la IA marcó como troyano
            Integer pidAtacante = alerta.getLogRed().getThreadId();

            // 2. Nos conectamos con tu script mitigador.py en Ubuntu
            RestTemplate restTemplate = new RestTemplate();

            // REEMPLAZA LA X CON EL NÚMERO FINAL DE LA IP DE TU UBUNTU
            String urlAgenteUbuntu = "http://192.168.1.41:5001/bloquear";

            Map<String, Integer> peticion = new HashMap<>();
            peticion.put("pid", pidAtacante); // Enviamos el PID en el JSON

            // ¡FUEGO! Disparamos la orden al sistema operativo
            restTemplate.postForEntity(urlAgenteUbuntu, peticion, String.class);

            // 3. Actualizamos el estado
            alerta.setEstado("RESUELTO");
            alerta.setFechaResolucion(LocalDateTime.now());

            alertaRepository.save(alerta);

            return ResponseEntity.ok(Map.of("mensaje", "Proceso aniquilado exitosamente y alerta resuelta"));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Error al mitigar: " + e.getMessage()));
        }
    }
}
package com.seguridad.mitigacion_troyanos.service;

import com.seguridad.mitigacion_troyanos.entity.Alerta;
import com.seguridad.mitigacion_troyanos.entity.LogRed;
import com.seguridad.mitigacion_troyanos.repository.AlertaRepository;
import com.seguridad.mitigacion_troyanos.repository.LogRedRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@Service
public class AnalisisRedService {

    @Autowired
    private LogRedRepository logRedRepository;

    @Autowired
    private AlertaRepository alertaRepository;

    private final RestTemplate restTemplate = new RestTemplate();
    private final String URL_IA_PYTHON = "http://127.0.0.1:5000/analizar";

    public LogRed procesarNuevoLog(Map<String, Object> payloadBruto) {
        try {
            System.out.println(" Enviando telemetría de proceso a Python...");
            ResponseEntity<Map> respuesta = restTemplate.postForEntity(URL_IA_PYTHON, payloadBruto, Map.class);
            Map<String, Object> cuerpoRespuesta = respuesta.getBody();

            System.out.println("Python respondió: " + cuerpoRespuesta);

            if (cuerpoRespuesta != null && cuerpoRespuesta.containsKey("es_troyano")) {

                Integer claseDetectada = ((Number) cuerpoRespuesta.get("clase_detectada")).intValue();
                Boolean esTroyano = (Boolean) cuerpoRespuesta.get("es_troyano");
                String mensajeAlerta = String.valueOf(cuerpoRespuesta.get("alerta"));

                LogRed logGuardado = new LogRed();

                // MAPEAMOS LAS NUEVAS VARIABLES DEL SENSOR DE UBUNTU
                if(payloadBruto.get("threadId") != null) {
                    logGuardado.setThreadId(((Number) payloadBruto.get("threadId")).intValue());
                }
                if(payloadBruto.get("args") != null) {
                    logGuardado.setArgs(String.valueOf(payloadBruto.get("args")));
                }
                if(payloadBruto.get("hostName") != null) {
                    logGuardado.setHostName(String.valueOf(payloadBruto.get("hostName")));
                }
                if(payloadBruto.get("eventName") != null) {
                    logGuardado.setEventName(String.valueOf(payloadBruto.get("eventName")));
                }

                logGuardado.setClaseDetectada(claseDetectada);
                logGuardado.setEsTroyano(esTroyano);

                logGuardado = logRedRepository.save(logGuardado);

                if (esTroyano) {
                    Alerta nuevaAlerta = new Alerta();
                    nuevaAlerta.setLogRed(logGuardado);
                    // El mensaje ahora revela el PID y el comando exacto del atacante
                    nuevaAlerta.setMensaje(mensajeAlerta + " | Comando: " + logGuardado.getArgs() + " | PID: " + logGuardado.getThreadId());
                    alertaRepository.save(nuevaAlerta);
                }

                return logGuardado;
            } else {
                System.err.println(" La respuesta de Python no tiene el formato esperado.");
            }

        } catch (Exception e) {
            System.err.println(" Error en AnalisisRedService: " + e.getMessage());
            e.printStackTrace();
        }

        return null;
    }
}
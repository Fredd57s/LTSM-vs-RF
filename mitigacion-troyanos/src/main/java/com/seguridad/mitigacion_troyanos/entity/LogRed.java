package com.seguridad.mitigacion_troyanos.entity;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

@Data
@Entity
@Table(name = "logs_red") // Le cambiamos el nombre en MySQL para que tenga sentido
public class LogRed { // Mantenemos el nombre de la clase para no dañar tu LogRedRepository

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // NUEVAS CARACTERÍSTICAS HIDS (Prevención de Procesos)
    @Column(name = "thread_id")
    private Integer threadId; // Este es el PID del proceso en Ubuntu

    @Column(length = 500)
    private String args; // El comando ejecutado (Ej: "nc -lvnp 4444")

    @Column(name = "host_name")
    private String hostName;

    @Column(name = "event_name")
    private String eventName;

    // Resultados que nos devuelve la IA de Python
    @Column(name = "clase_detectada")
    private Integer claseDetectada;

    @Column(name = "es_troyano")
    private Boolean esTroyano;

    @Column(name = "fecha_captura")
    private LocalDateTime fechaCaptura;

    @PrePersist
    protected void onCreate() {
        this.fechaCaptura = LocalDateTime.now();
    }
}
package com.seguridad.mitigacion_troyanos.entity;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDateTime;

@Data
@Entity
@Table(name = "alertas")
public class Alerta {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // Relación: Una alerta pertenece a un registro de log específico
    @OneToOne
    @JoinColumn(name = "log_id", referencedColumnName = "id", nullable = false)
    private LogRed logRed;

    @Column(nullable = false)
    private String mensaje; // Ejemplo: "TROYANO DETECTADO en puerto 80"

    @Column(nullable = false, length = 20)
    private String estado; // "PENDIENTE", "EN_ANALISIS", "RESUELTA"

    @Column(name = "fecha_generacion", updatable = false)
    private LocalDateTime fechaGeneracion;

    @Column(name = "fecha_resolucion")
    private LocalDateTime fechaResolucion;

    // Relación: Qué usuario resolvió esta alerta
    @ManyToOne
    @JoinColumn(name = "resuelto_por_usuario_id")
    private Usuario resueltoPor;

    @PrePersist
    protected void onCreate() {
        this.fechaGeneracion = LocalDateTime.now();
        if (this.estado == null) {
            this.estado = "PENDIENTE";
        }
    }
}
package com.seguridad.mitigacion_troyanos.repository;
import com.seguridad.mitigacion_troyanos.entity.Alerta;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface AlertaRepository extends JpaRepository<Alerta, Long> {
}
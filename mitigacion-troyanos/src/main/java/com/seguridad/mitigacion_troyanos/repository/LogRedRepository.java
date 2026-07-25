package com.seguridad.mitigacion_troyanos.repository;

import com.seguridad.mitigacion_troyanos.entity.LogRed;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface LogRedRepository extends JpaRepository<LogRed, Long> {
}
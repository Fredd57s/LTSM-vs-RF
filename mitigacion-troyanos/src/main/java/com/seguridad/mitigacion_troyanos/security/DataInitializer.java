package com.seguridad.mitigacion_troyanos.security;

import com.seguridad.mitigacion_troyanos.entity.Usuario;
import com.seguridad.mitigacion_troyanos.repository.UsuarioRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

@Component
public class DataInitializer implements CommandLineRunner {

    @Autowired
    private UsuarioRepository usuarioRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @Override
    public void run(String... args) throws Exception {

        String emailAdmin = "experta@red.com";
        Usuario admin = usuarioRepository.findByEmail(emailAdmin);

        if (admin == null) {
            // Si no existe, la creamos desde cero
            admin = new Usuario();
            admin.setNombre("Supervisora Experta");
            admin.setEmail(emailAdmin);
            admin.setPassword(passwordEncoder.encode("1234567"));
            admin.setRol("ROLE_ADMIN");

            usuarioRepository.save(admin);
            System.out.println("✅ Usuario administrador CREADO con éxito y contraseña encriptada.");
        } else {
            // Si ya existe (por el insert manual de antes), le forzamos la contraseña correcta
            admin.setPassword(passwordEncoder.encode("1234567"));
            usuarioRepository.save(admin);
            System.out.println("✅ Usuario administrador ACTUALIZADO con la contraseña encriptada correcta.");
        }
    }
}
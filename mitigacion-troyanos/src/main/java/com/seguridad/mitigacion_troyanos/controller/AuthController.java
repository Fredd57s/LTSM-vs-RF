package com.seguridad.mitigacion_troyanos.controller;

import com.seguridad.mitigacion_troyanos.entity.Usuario;
import com.seguridad.mitigacion_troyanos.repository.UsuarioRepository;
import com.seguridad.mitigacion_troyanos.security.JwtUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.Collections;
import java.util.Map;

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = "*")
public class AuthController {

    @Autowired
    private JwtUtil jwtUtil;

    @Autowired
    private UsuarioRepository usuarioRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @PostMapping("/login")
    public ResponseEntity<?> login(@RequestBody Map<String, String> credenciales) {
        String email = credenciales.get("email");
        String password = credenciales.get("password");

        // Buscamos al supervisor en la base de datos
        Usuario usuario = usuarioRepository.findByEmail(email);

        // Si existe y la contraseña encriptada coincide
        if (usuario != null && passwordEncoder.matches(password, usuario.getPassword())) {
            String token = jwtUtil.generarToken(email);
            return ResponseEntity.ok(Collections.singletonMap("token", token));
        }

        // Si se equivoca
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED).body("Credenciales inválidas");
    }
}
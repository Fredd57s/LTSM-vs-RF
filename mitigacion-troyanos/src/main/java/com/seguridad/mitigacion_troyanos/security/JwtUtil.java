package com.seguridad.mitigacion_troyanos.security;
import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.io.Decoders;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Component;

import java.security.Key;
import java.util.Date;
import java.util.function.Function;

@Component
public class JwtUtil {

    // Esta es tu "Firma Secreta". En un entorno real se guarda en variables de entorno.
    // Debe ser una cadena Base64 larga por seguridad.
    private static final String SECRET_KEY = "Q2xhdmVTZWNyZXRhTXV5U2VndXJhUGFyYU1pdGlnYWNpb25Ucm95YW5vc1Byb3llY3RvMjAyNg==";

    // El token durará 10 horas antes de expirar
    private static final long EXPIRATION_TIME = 1000 * 60 * 60 * 10;

    // 1. Generar el Token
    public String generarToken(String emailUsuario) {
        return Jwts.builder()
                .setSubject(emailUsuario)
                .setIssuedAt(new Date(System.currentTimeMillis()))
                .setExpiration(new Date(System.currentTimeMillis() + EXPIRATION_TIME))
                .signWith(getSigningKey(), SignatureAlgorithm.HS256)
                .compact();
    }

    // 2. Extraer el correo del Token para saber quién está haciendo la petición
    public String extraerEmail(String token) {
        return extractClaim(token, Claims::getSubject);
    }

    // 3. Validar si el Token sigue activo y pertenece al usuario
    public boolean validarToken(String token, String emailUsuario) {
        final String email = extraerEmail(token);
        return (email.equals(emailUsuario) && !isTokenExpired(token));
    }

    private boolean isTokenExpired(String token) {
        return extractClaim(token, Claims::getExpiration).before(new Date());
    }

    private <T> T extractClaim(String token, Function<Claims, T> claimsResolver) {
        final Claims claims = Jwts.parserBuilder()
                .setSigningKey(getSigningKey())
                .build()
                .parseClaimsJws(token)
                .getBody();
        return claimsResolver.apply(claims);
    }

    private Key getSigningKey() {
        byte[] keyBytes = Decoders.BASE64.decode(SECRET_KEY);
        return Keys.hmacShaKeyFor(keyBytes);
    }
}
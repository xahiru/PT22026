package com.smartlib.dto.auth;

import java.time.Instant;

/** Returned by register and login. Send the token as "Authorization: Bearer &lt;token&gt;". */
public record AuthResponse(String token, String tokenType, Instant expiresAt, UserResponse user) {

    public AuthResponse(String token, Instant expiresAt, UserResponse user) {
        this(token, "Bearer", expiresAt, user);
    }
}

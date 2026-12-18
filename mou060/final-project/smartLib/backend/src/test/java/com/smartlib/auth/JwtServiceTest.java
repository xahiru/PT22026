package com.smartlib.auth;

import com.smartlib.config.SecurityProperties;
import com.smartlib.entity.Role;
import com.smartlib.security.JwtService;
import com.smartlib.security.UserPrincipal;
import org.junit.jupiter.api.Test;

import java.time.Duration;
import java.util.Arrays;
import java.util.Base64;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class JwtServiceTest {

    private static final String SECRET = "dGVzdC1vbmx5LWp3dC1zZWNyZXQtZm9yLXNtYXJ0bGliLXVuaXQtdGVzdHM=";
    private final UserPrincipal admin = new UserPrincipal(7L, "admin@example.com", "hash", Role.ADMIN);

    @Test
    void issuedTokenRoundTrips() {
        JwtService service = new JwtService(new SecurityProperties(SECRET, Duration.ofHours(1)));
        var claims = service.parse(service.issue(admin).token()).orElseThrow();
        assertThat(claims.userId()).isEqualTo(7L);
        assertThat(claims.email()).isEqualTo("admin@example.com");
        assertThat(claims.role()).isEqualTo(Role.ADMIN);
    }

    @Test
    void acceptsUrlSafeBase64Secret() {
        byte[] key = new byte[48];
        Arrays.fill(key, (byte) 0xff);
        String urlSafeSecret = Base64.getUrlEncoder().withoutPadding().encodeToString(key);
        JwtService service = new JwtService(new SecurityProperties(urlSafeSecret, Duration.ofHours(1)));

        assertThat(service.parse(service.issue(admin).token())).isPresent();
    }

    @Test
    void tamperedTokenIsRejected() {
        JwtService service = new JwtService(new SecurityProperties(SECRET, Duration.ofHours(1)));
        String token = service.issue(admin).token();
        String tampered = token.substring(0, token.length() - 2) + (token.endsWith("A") ? "BB" : "AA");
        assertThat(service.parse(tampered)).isEmpty();
    }

    @Test
    void tokenSignedWithAnotherKeyIsRejected() {
        JwtService other = new JwtService(new SecurityProperties(
                "YW5vdGhlci1zZWNyZXQta2V5LXRoYXQtaXMtbG9uZy1lbm91Z2gtZm9yLWhzMjU2", Duration.ofHours(1)));
        JwtService service = new JwtService(new SecurityProperties(SECRET, Duration.ofHours(1)));
        assertThat(service.parse(other.issue(admin).token())).isEmpty();
    }

    @Test
    void expiredTokenIsRejected() {
        JwtService service = new JwtService(new SecurityProperties(SECRET, Duration.ofSeconds(-5)));
        assertThat(service.parse(service.issue(admin).token())).isEmpty();
    }

    @Test
    void shortSecretIsRefused() {
        assertThatThrownBy(() -> new JwtService(new SecurityProperties("c2hvcnQ=", Duration.ofHours(1))))
                .isInstanceOf(IllegalStateException.class);
    }
}

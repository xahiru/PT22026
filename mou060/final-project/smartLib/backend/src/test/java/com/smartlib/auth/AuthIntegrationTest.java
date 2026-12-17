package com.smartlib.auth;

import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.support.IntegrationTest;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;

import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class AuthIntegrationTest extends IntegrationTest {

    @Test
    void registerCreatesUserWithHashedPasswordAndReturnsToken() throws Exception {
        mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("name", "John Smith", "email", "John@Example.com",
                                "password", "StrongPassword123"))))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.token").isNotEmpty())
                .andExpect(jsonPath("$.tokenType").value("Bearer"))
                .andExpect(jsonPath("$.user.email").value("john@example.com"))
                .andExpect(jsonPath("$.user.role").value("USER"))
                .andExpect(jsonPath("$.user.password").doesNotExist());

        User saved = users.findByEmailIgnoreCase("john@example.com").orElseThrow();
        assertThat(saved.getPassword()).isNotEqualTo("StrongPassword123").startsWith("$2");
        assertThat(passwordEncoder.matches("StrongPassword123", saved.getPassword())).isTrue();
    }

    @Test
    void registerIgnoresAttemptToBecomeAdmin() throws Exception {
        mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("name", "Mallory", "email", "mallory@example.com",
                                "password", "StrongPassword123", "role", "ADMIN"))))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.user.role").value("USER"));
        assertThat(users.findByEmailIgnoreCase("mallory@example.com").orElseThrow().getRole()).isEqualTo(Role.USER);
    }

    @Test
    void registerRejectsDuplicateEmailCaseInsensitively() throws Exception {
        createUser("taken@example.com", Role.USER);
        mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("name", "Other", "email", "TAKEN@example.com",
                                "password", "StrongPassword123"))))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.status").value(409))
                .andExpect(jsonPath("$.message").value("An account with this email already exists"));
    }

    @Test
    void registerValidatesInput() throws Exception {
        mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("name", "", "email", "not-an-email", "password", "short"))))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fieldErrors.length()").value(3));
    }

    @Test
    void loginReturnsTokenForValidCredentials() throws Exception {
        createUser("reader@example.com", Role.USER);
        String body = mvc.perform(post("/api/v1/auth/login").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("email", "Reader@example.com", "password", "Password123"))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.user.email").value("reader@example.com"))
                .andReturn().getResponse().getContentAsString();

        String token = parse(body).get("token").asText();
        mvc.perform(get("/api/v1/auth/me").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.email").value("reader@example.com"));
    }

    @Test
    void loginRejectsWrongPasswordAndUnknownEmailTheSameWay() throws Exception {
        createUser("reader@example.com", Role.USER);
        mvc.perform(post("/api/v1/auth/login").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("email", "reader@example.com", "password", "WrongPassword"))))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.message").value("Invalid email or password"));
        mvc.perform(post("/api/v1/auth/login").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("email", "nobody@example.com", "password", "Password123"))))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.message").value("Invalid email or password"));
    }

    @Test
    void protectedEndpointRequiresValidToken() throws Exception {
        mvc.perform(get("/api/v1/auth/me"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401));
        mvc.perform(get("/api/v1/auth/me").header("Authorization", "Bearer not.a.jwt"))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void tokenOfDeletedUserIsRejected() throws Exception {
        User user = createUser("gone@example.com", Role.USER);
        String token = bearer(user);
        users.delete(user);
        mvc.perform(get("/api/v1/auth/me").header("Authorization", token))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void userCannotReachAdminEndpoints() throws Exception {
        User user = createUser("reader@example.com", Role.USER);
        mvc.perform(post("/api/v1/books").header("Authorization", bearer(user))
                        .contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.status").value(403));
    }
}

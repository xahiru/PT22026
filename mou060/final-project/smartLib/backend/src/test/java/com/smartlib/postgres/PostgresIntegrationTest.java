package com.smartlib.postgres;

import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.exception.ConflictException;
import com.smartlib.security.UserPrincipal;
import com.smartlib.service.LoanService;
import com.smartlib.support.IntegrationTest;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.MediaType;
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.patch;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * Runs the main flows against a real PostgreSQL 16 in Docker (Testcontainers). Skipped, not failed,
 * when Docker isn't available.
 */
@Testcontainers(disabledWithoutDocker = true)
@TestPropertySource(properties = "spring.jpa.hibernate.ddl-auto=create-drop")
class PostgresIntegrationTest extends IntegrationTest {

    @Container
    @ServiceConnection
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

    @Autowired
    private LoanService loanService;

    @Test
    void registerLoginBorrowAndReturnOnPostgres() throws Exception {
        String admin = bearer(createUser("admin@example.com", Role.ADMIN));
        String created = mvc.perform(post("/api/v1/books").header("Authorization", admin)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("title", "Dune", "author", "Frank Herbert",
                                "genre", "Science Fiction", "totalCopies", 1))))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        long bookId = parse(created).get("id").asLong();

        String auth = mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("name", "Reader", "email", "reader@example.com",
                                "password", "StrongPassword123"))))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        String token = "Bearer " + parse(auth).get("token").asText();

        String loan = mvc.perform(post("/api/v1/loans").header("Authorization", token)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", bookId))))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        long loanId = parse(loan).get("id").asLong();

        mvc.perform(get("/api/v1/books").param("q", "dune").param("available", "false"))
                .andExpect(jsonPath("$.totalElements").value(1));
        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", token))
                .andExpect(status().isOk());
        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", token))
                .andExpect(status().isConflict());
        mvc.perform(get("/api/v1/books/" + bookId)).andExpect(jsonPath("$.availableCopies").value(1));
    }

    @Test
    void concurrentBorrowsOfLastCopyOnPostgres() throws Exception {
        var book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        List<UserPrincipal> borrowers = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            borrowers.add(UserPrincipal.from(createUser("u" + i + "@example.com", Role.USER)));
        }
        ExecutorService pool = Executors.newFixedThreadPool(borrowers.size());
        CountDownLatch start = new CountDownLatch(1);
        try {
            List<Future<Boolean>> futures = new ArrayList<>();
            for (UserPrincipal p : borrowers) {
                futures.add(pool.submit(() -> {
                    start.await();
                    try {
                        loanService.borrow(p, book.getId());
                        return true;
                    } catch (ConflictException e) {
                        return false;
                    }
                }));
            }
            start.countDown();
            long successes = 0;
            for (Future<Boolean> f : futures) {
                if (f.get(30, TimeUnit.SECONDS)) {
                    successes++;
                }
            }
            assertThat(successes).isEqualTo(1);
        } finally {
            pool.shutdownNow();
        }
        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isZero();
    }

    @Test
    void databaseConstraintsAreEnforced() {
        User user = createUser("dup@example.com", Role.USER);
        assertThat(user.getId()).isNotNull();
        assertThatThrownBy(() -> users.saveAndFlush(new User("Dup", "dup@example.com", "x", Role.USER)))
                .isInstanceOf(DataIntegrityViolationException.class);

        var book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        book.setAvailableCopies(5);
        assertThatThrownBy(() -> books.saveAndFlush(book)).isInstanceOf(DataIntegrityViolationException.class);
    }
}

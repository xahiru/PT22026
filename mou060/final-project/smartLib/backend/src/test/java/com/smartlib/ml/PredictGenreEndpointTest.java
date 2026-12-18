package com.smartlib.ml;

import com.smartlib.entity.Role;
import com.smartlib.support.IntegrationTest;
import com.smartlib.support.StubMlServer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.Map;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class PredictGenreEndpointTest extends IntegrationTest {

    private static final StubMlServer ML = start();

    private String adminToken;

    private static StubMlServer start() {
        try {
            return new StubMlServer();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    @DynamicPropertySource
    static void mlUrl(DynamicPropertyRegistry registry) {
        registry.add("ml.service.url", ML::url);
    }

    @AfterAll
    static void stop() {
        ML.close();
    }

    @BeforeEach
    void setUp() {
        adminToken = bearer(createUser("admin@example.com", Role.ADMIN));
    }

    private String request() throws Exception {
        return toJson(Map.of("title", "Orbital Rescue", "description", "A spaceship crew rescues astronauts on Mars."));
    }

    @Test
    void adminGetsPredictionInCamelCase() throws Exception {
        ML.reply(200, "{\"predicted_genre\":\"Science Fiction\",\"confidence\":0.87}");
        mvc.perform(post("/api/v1/books/predict-genre").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(request()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.predictedGenre").value("Science Fiction"))
                .andExpect(jsonPath("$.confidence").value(0.87));
    }

    @Test
    void mlOutageIsReportedAs503WithoutFakePrediction() throws Exception {
        ML.reply(503, "{\"detail\":\"Genre model is unavailable\"}");
        mvc.perform(post("/api/v1/books/predict-genre").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(request()))
                .andExpect(status().isServiceUnavailable())
                .andExpect(jsonPath("$.status").value(503))
                .andExpect(jsonPath("$.predictedGenre").doesNotExist())
                .andExpect(jsonPath("$.message")
                        .value("Genre prediction is unavailable right now; please enter the genre manually"));
    }

    @Test
    void blankDescriptionIsRejectedBeforeCallingMl() throws Exception {
        mvc.perform(post("/api/v1/books/predict-genre").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("title", "Orbital Rescue", "description", "   "))))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fieldErrors[0].field").value("description"));
    }

    @Test
    void predictionRequiresAdmin() throws Exception {
        String userToken = bearer(createUser("reader@example.com", Role.USER));
        mvc.perform(post("/api/v1/books/predict-genre").header("Authorization", userToken)
                        .contentType(MediaType.APPLICATION_JSON).content(request()))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/v1/books/predict-genre")
                        .contentType(MediaType.APPLICATION_JSON).content(request()))
                .andExpect(status().isUnauthorized());
    }
}

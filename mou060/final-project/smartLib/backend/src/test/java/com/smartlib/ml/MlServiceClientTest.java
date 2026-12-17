package com.smartlib.ml;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartlib.client.MlPredictionResult;
import com.smartlib.client.MlServiceClient;
import com.smartlib.config.MlServiceProperties;
import com.smartlib.exception.BadRequestException;
import com.smartlib.exception.MlServiceUnavailableException;
import com.smartlib.support.StubMlServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.web.client.RestClient;

import java.net.ServerSocket;
import java.time.Duration;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class MlServiceClientTest {

    private StubMlServer server;
    private MlServiceClient client;

    @BeforeEach
    void setUp() throws Exception {
        server = new StubMlServer();
        client = clientFor(server.url());
    }

    @AfterEach
    void tearDown() {
        server.close();
    }

    private static MlServiceClient clientFor(String url) {
        return new MlServiceClient(RestClient.builder(),
                new MlServiceProperties(url, Duration.ofMillis(500), Duration.ofMillis(800)));
    }

    @Test
    void sendsTitleAndDescriptionAndParsesPrediction() throws Exception {
        server.reply(200, "{\"predicted_genre\":\"Science Fiction\",\"confidence\":0.5988723667492277}");

        MlPredictionResult result = client.predict("Orbital Rescue", "A spaceship crew rescues astronauts on Mars.");

        assertThat(result.predictedGenre()).isEqualTo("Science Fiction");
        assertThat(result.confidence()).isEqualTo(0.5988723667492277);
        var sent = new ObjectMapper().readTree(server.lastRequestBody());
        assertThat(sent.get("title").asText()).isEqualTo("Orbital Rescue");
        assertThat(sent.get("description").asText()).isEqualTo("A spaceship crew rescues astronauts on Mars.");
    }

    @Test
    void modelUnavailableBecomesServiceUnavailable() {
        server.reply(503, "{\"detail\":\"Genre model is unavailable\"}");
        assertThatThrownBy(() -> client.predict("T", "D")).isInstanceOf(MlServiceUnavailableException.class);
    }

    @Test
    void serverErrorBecomesServiceUnavailable() {
        server.reply(500, "Internal Server Error");
        assertThatThrownBy(() -> client.predict("T", "D")).isInstanceOf(MlServiceUnavailableException.class);
    }

    @Test
    void validationErrorFromMlBecomesBadRequest() {
        server.reply(422, "{\"detail\":[{\"loc\":[\"body\",\"title\"],\"msg\":\"too short\"}]}");
        assertThatThrownBy(() -> client.predict("T", "D")).isInstanceOf(BadRequestException.class);
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "{\"predicted_genre\":\"\",\"confidence\":0.5}",
            "{\"predicted_genre\":\"Fantasy\",\"confidence\":1.5}",
            "{\"predicted_genre\":\"Fantasy\",\"confidence\":-0.1}",
            "{\"predicted_genre\":\"Fantasy\"}",
            "{\"confidence\":0.4}",
            "not json at all"
    })
    void invalidResponsesAreRejectedNotFabricated(String body) {
        server.reply(200, body);
        assertThatThrownBy(() -> client.predict("T", "D")).isInstanceOf(MlServiceUnavailableException.class);
    }

    @Test
    void slowResponseTimesOut() {
        server.replySlowly(Duration.ofSeconds(3), "{\"predicted_genre\":\"Fantasy\",\"confidence\":0.9}");
        long start = System.nanoTime();
        assertThatThrownBy(() -> client.predict("T", "D")).isInstanceOf(MlServiceUnavailableException.class);
        assertThat(Duration.ofNanos(System.nanoTime() - start)).isLessThan(Duration.ofSeconds(2));
    }

    @Test
    void unreachableServiceBecomesServiceUnavailable() throws Exception {
        int freePort;
        try (ServerSocket socket = new ServerSocket(0)) {
            freePort = socket.getLocalPort();
        }
        MlServiceClient unreachable = clientFor("http://127.0.0.1:" + freePort);
        assertThatThrownBy(() -> unreachable.predict("T", "D")).isInstanceOf(MlServiceUnavailableException.class);
    }
}

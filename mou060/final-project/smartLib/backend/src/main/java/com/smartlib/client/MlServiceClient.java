package com.smartlib.client;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.smartlib.config.MlServiceProperties;
import com.smartlib.exception.BadRequestException;
import com.smartlib.exception.MlServiceUnavailableException;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.HttpStatusCodeException;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

/**
 * HTTP client for {@code POST {ml.service.url}/predict}.
 * <p>
 * Contract (ml/README.md): request {"title","description"}, response {"predicted_genre","confidence"};
 * 422 for invalid input, 503 when the model isn't loaded. Any failure to obtain a valid prediction is
 * reported as {@link MlServiceUnavailableException}; a prediction is never invented.
 */
@Component
public class MlServiceClient {

    private final RestClient restClient;

    public MlServiceClient(RestClient.Builder builder, MlServiceProperties properties) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(properties.connectTimeout());
        factory.setReadTimeout(properties.readTimeout());
        this.restClient = builder
                .baseUrl(properties.url())
                .requestFactory(factory)
                .build();
    }

    public MlPredictionResult predict(String title, String description) {
        MlResponse response;
        try {
            response = restClient.post()
                    .uri("/predict")
                    .contentType(MediaType.APPLICATION_JSON)
                    .accept(MediaType.APPLICATION_JSON)
                    .body(new MlRequest(title, description))
                    .retrieve()
                    .body(MlResponse.class);
        } catch (HttpStatusCodeException e) {
            if (e.getStatusCode().isSameCodeAs(HttpStatus.UNPROCESSABLE_ENTITY)) {
                throw new BadRequestException("The prediction service rejected the title or description");
            }
            throw new MlServiceUnavailableException(
                    "Genre prediction is unavailable right now; please enter the genre manually", e);
        } catch (RestClientException e) {
            // Connection refused, DNS failure, timeout, or a body that isn't the expected JSON.
            throw new MlServiceUnavailableException(
                    "Genre prediction is unavailable right now; please enter the genre manually", e);
        }
        return validate(response);
    }

    private static MlPredictionResult validate(MlResponse response) {
        if (response == null || response.predictedGenre() == null || response.predictedGenre().isBlank()
                || response.confidence() == null || response.confidence().isNaN()
                || response.confidence() < 0 || response.confidence() > 1) {
            throw new MlServiceUnavailableException("The prediction service returned an invalid response");
        }
        return new MlPredictionResult(response.predictedGenre().trim(), response.confidence());
    }

    record MlRequest(String title, String description) {
    }

    record MlResponse(@JsonProperty("predicted_genre") String predictedGenre,
                      @JsonProperty("confidence") Double confidence) {
    }
}

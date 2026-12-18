package com.smartlib.service;

import com.smartlib.client.MlPredictionResult;
import com.smartlib.client.MlServiceClient;
import com.smartlib.dto.ml.GenrePredictionRequest;
import com.smartlib.dto.ml.GenrePredictionResponse;
import org.springframework.stereotype.Service;

@Service
public class GenrePredictionService {

    private final MlServiceClient client;

    public GenrePredictionService(MlServiceClient client) {
        this.client = client;
    }

    public GenrePredictionResponse predict(GenrePredictionRequest request) {
        MlPredictionResult result = client.predict(request.title().trim(), request.description().trim());
        return new GenrePredictionResponse(result.predictedGenre(), result.confidence());
    }
}

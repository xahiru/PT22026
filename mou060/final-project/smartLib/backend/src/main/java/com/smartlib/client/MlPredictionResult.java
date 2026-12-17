package com.smartlib.client;

/** A validated prediction: non-blank genre and a probability between 0 and 1. */
public record MlPredictionResult(String predictedGenre, double confidence) {
}

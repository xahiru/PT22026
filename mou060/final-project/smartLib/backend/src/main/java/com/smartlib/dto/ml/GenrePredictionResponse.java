package com.smartlib.dto.ml;

/** confidence is the model's highest class probability (0-1); it is not calibrated. */
public record GenrePredictionResponse(String predictedGenre, double confidence) {
}

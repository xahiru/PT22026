package com.smartlib.dto.ml;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Same limits as the ML service (after trimming): title 1-512, description 1-100000 characters. */
public record GenrePredictionRequest(
        @NotBlank(message = "Title is required")
        @Size(max = 512, message = "Title must be at most 512 characters")
        String title,

        @NotBlank(message = "Description is required for genre prediction")
        @Size(max = 100_000, message = "Description must be at most 100000 characters")
        String description
) {
}

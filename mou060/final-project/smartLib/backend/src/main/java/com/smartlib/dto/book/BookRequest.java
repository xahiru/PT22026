package com.smartlib.dto.book;

import com.smartlib.validation.Isbn;
import jakarta.validation.constraints.AssertTrue;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.PositiveOrZero;
import jakarta.validation.constraints.Size;

/**
 * Body of POST and PUT /api/v1/books.
 * <p>
 * {@code availableCopies} is optional and only honoured on create (default: all copies). On update
 * it is recalculated from the copies currently on loan, so an edit can never corrupt the count.
 */
public record BookRequest(
        @NotBlank(message = "Title is required")
        @Size(max = 255, message = "Title must be at most 255 characters")
        String title,

        @NotBlank(message = "Author is required")
        @Size(max = 255, message = "Author must be at most 255 characters")
        String author,

        @Size(max = 100_000, message = "Description must be at most 100000 characters")
        String description,

        @Isbn
        String isbn,

        @Min(value = 0, message = "Publication year cannot be negative")
        @Max(value = 2100, message = "Publication year is not plausible")
        Integer publicationYear,

        @Size(max = 100, message = "Genre must be at most 100 characters")
        String genre,

        @Size(max = 100, message = "Predicted genre must be at most 100 characters")
        String predictedGenre,

        @DecimalMin(value = "0.0", message = "Prediction confidence cannot be less than 0")
        @DecimalMax(value = "1.0", message = "Prediction confidence cannot exceed 1")
        Double predictedGenreConfidence,

        @NotNull(message = "Total copies is required")
        @PositiveOrZero(message = "Total copies cannot be negative")
        Integer totalCopies,

        @PositiveOrZero(message = "Available copies cannot be negative")
        Integer availableCopies
) {

    @AssertTrue(message = "Available copies cannot exceed total copies")
    public boolean isAvailableWithinTotal() {
        return availableCopies == null || totalCopies == null || availableCopies <= totalCopies;
    }

    @AssertTrue(message = "Prediction confidence requires a predicted genre")
    public boolean isPredictionConfidenceValid() {
        return predictedGenreConfidence == null || (predictedGenre != null && !predictedGenre.isBlank());
    }
}

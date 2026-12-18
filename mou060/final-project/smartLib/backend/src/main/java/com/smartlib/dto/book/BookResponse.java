package com.smartlib.dto.book;

import com.smartlib.entity.Book;

import java.time.Instant;

public record BookResponse(
        Long id,
        String title,
        String author,
        String description,
        String isbn,
        Integer publicationYear,
        String genre,
        String predictedGenre,
        Double predictedGenreConfidence,
        int totalCopies,
        int availableCopies,
        boolean available,
        boolean archived,
        Instant createdAt,
        Instant updatedAt
) {

    public static BookResponse from(Book b) {
        return new BookResponse(b.getId(), b.getTitle(), b.getAuthor(), b.getDescription(), b.getIsbn(),
                b.getPublicationYear(), b.getGenre(), b.getPredictedGenre(), b.getPredictedGenreConfidence(), b.getTotalCopies(),
                b.getAvailableCopies(), b.getAvailableCopies() > 0, b.isArchived(), b.getCreatedAt(),
                b.getUpdatedAt());
    }
}

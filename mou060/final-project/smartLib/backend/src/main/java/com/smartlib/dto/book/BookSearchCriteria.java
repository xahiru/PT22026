package com.smartlib.dto.book;

/**
 * Query parameters of GET /api/v1/books. All are optional and combined with AND.
 *
 * @param q               matches title OR author (case-insensitive, substring)
 * @param title           substring of the title
 * @param author          substring of the author
 * @param genre           exact genre, case-insensitive
 * @param available       true: at least one copy on the shelf; false: none
 * @param includeArchived admins only; ignored for everyone else
 */
public record BookSearchCriteria(String q, String title, String author, String genre, Boolean available,
                                 boolean includeArchived) {
}

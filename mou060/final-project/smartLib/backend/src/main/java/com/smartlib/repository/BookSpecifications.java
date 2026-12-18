package com.smartlib.repository;

import com.smartlib.dto.book.BookSearchCriteria;
import com.smartlib.entity.Book;
import jakarta.persistence.criteria.Predicate;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.util.StringUtils;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public final class BookSpecifications {

    private BookSpecifications() {
    }

    public static Specification<Book> matching(BookSearchCriteria c) {
        return (root, query, cb) -> {
            List<Predicate> predicates = new ArrayList<>();
            if (!c.includeArchived()) {
                predicates.add(cb.isFalse(root.get("archived")));
            }
            if (StringUtils.hasText(c.q())) {
                String like = like(c.q());
                predicates.add(cb.or(
                        cb.like(cb.lower(root.get("title")), like, '\\'),
                        cb.like(cb.lower(root.get("author")), like, '\\')));
            }
            if (StringUtils.hasText(c.title())) {
                predicates.add(cb.like(cb.lower(root.get("title")), like(c.title()), '\\'));
            }
            if (StringUtils.hasText(c.author())) {
                predicates.add(cb.like(cb.lower(root.get("author")), like(c.author()), '\\'));
            }
            if (StringUtils.hasText(c.genre())) {
                predicates.add(cb.equal(cb.lower(root.get("genre")), c.genre().trim().toLowerCase(Locale.ROOT)));
            }
            if (c.available() != null) {
                predicates.add(c.available()
                        ? cb.greaterThan(root.get("availableCopies"), 0)
                        : cb.equal(root.get("availableCopies"), 0));
            }
            return cb.and(predicates.toArray(Predicate[]::new));
        };
    }

    /** Substring pattern with LIKE wildcards in the user's input escaped. */
    private static String like(String raw) {
        String escaped = raw.trim().toLowerCase(Locale.ROOT)
                .replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_");
        return "%" + escaped + "%";
    }
}

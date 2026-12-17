package com.smartlib.repository;

import com.smartlib.entity.Loan;
import com.smartlib.entity.LoanStatus;
import jakarta.persistence.criteria.Predicate;
import org.springframework.data.jpa.domain.Specification;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;

public final class LoanSpecifications {

    private LoanSpecifications() {
    }

    /**
     * @param status effective status: OVERDUE means stored ACTIVE and past due; ACTIVE means stored
     *               ACTIVE and not yet due; RETURNED is stored as such. Null matches all.
     */
    public static Specification<Loan> matching(Long userId, Long bookId, LoanStatus status, Instant now) {
        return (root, query, cb) -> {
            List<Predicate> p = new ArrayList<>();
            if (userId != null) {
                p.add(cb.equal(root.get("user").get("id"), userId));
            }
            if (bookId != null) {
                p.add(cb.equal(root.get("book").get("id"), bookId));
            }
            if (status != null) {
                switch (status) {
                    case RETURNED -> p.add(cb.equal(root.get("status"), LoanStatus.RETURNED));
                    case ACTIVE -> {
                        p.add(cb.equal(root.get("status"), LoanStatus.ACTIVE));
                        p.add(cb.greaterThanOrEqualTo(root.get("dueAt"), now));
                    }
                    case OVERDUE -> {
                        p.add(cb.equal(root.get("status"), LoanStatus.ACTIVE));
                        p.add(cb.lessThan(root.get("dueAt"), now));
                    }
                }
            }
            return cb.and(p.toArray(Predicate[]::new));
        };
    }
}

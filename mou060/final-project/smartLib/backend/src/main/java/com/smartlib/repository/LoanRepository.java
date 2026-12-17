package com.smartlib.repository;

import com.smartlib.entity.Loan;
import com.smartlib.entity.LoanStatus;
import jakarta.persistence.LockModeType;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.Optional;

public interface LoanRepository extends JpaRepository<Loan, Long>, JpaSpecificationExecutor<Loan> {

    /** Row-level write lock: two concurrent returns of the same loan are serialised. */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select l from Loan l where l.id = :id")
    Optional<Loan> findByIdForUpdate(@Param("id") Long id);

    /** Loads book and user with each page to avoid one extra query per row. */
    @Override
    @EntityGraph(attributePaths = {"book", "user"})
    Page<Loan> findAll(Specification<Loan> spec, Pageable pageable);

    boolean existsByBookId(Long bookId);

    boolean existsByBookIdAndStatus(Long bookId, LoanStatus status);

    boolean existsByUserIdAndBookIdAndStatus(Long userId, Long bookId, LoanStatus status);

    long countByStatus(LoanStatus status);

    long countByStatusAndDueAtBefore(LoanStatus status, Instant now);
}

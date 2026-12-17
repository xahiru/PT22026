package com.smartlib.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.ForeignKey;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Index;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

import java.time.Instant;

@Entity
@Table(name = "loans", indexes = {
        @Index(name = "idx_loans_user", columnList = "user_id"),
        @Index(name = "idx_loans_book", columnList = "book_id"),
        @Index(name = "idx_loans_status", columnList = "status")
})
public class Loan {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id", nullable = false, foreignKey = @ForeignKey(name = "fk_loans_user"))
    private User user;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "book_id", nullable = false, foreignKey = @ForeignKey(name = "fk_loans_book"))
    private Book book;

    @Column(name = "borrowed_at", nullable = false, updatable = false)
    private Instant borrowedAt;

    @Column(name = "due_at", nullable = false)
    private Instant dueAt;

    @Column(name = "returned_at")
    private Instant returnedAt;

    /** Stored value is ACTIVE or RETURNED; see {@link #getEffectiveStatus(Instant)}. */
    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 10)
    private LoanStatus status = LoanStatus.ACTIVE;

    protected Loan() {
    }

    public Loan(User user, Book book, Instant borrowedAt, Instant dueAt) {
        this.user = user;
        this.book = book;
        this.borrowedAt = borrowedAt;
        this.dueAt = dueAt;
    }

    public boolean isReturned() {
        return status == LoanStatus.RETURNED;
    }

    public void markReturned(Instant when) {
        if (isReturned()) {
            throw new IllegalStateException("Loan already returned");
        }
        status = LoanStatus.RETURNED;
        returnedAt = when;
    }

    public LoanStatus getEffectiveStatus(Instant now) {
        if (status == LoanStatus.ACTIVE && dueAt.isBefore(now)) {
            return LoanStatus.OVERDUE;
        }
        return status;
    }

    public Long getId() {
        return id;
    }

    public User getUser() {
        return user;
    }

    public Book getBook() {
        return book;
    }

    public Instant getBorrowedAt() {
        return borrowedAt;
    }

    public Instant getDueAt() {
        return dueAt;
    }

    public Instant getReturnedAt() {
        return returnedAt;
    }

    public LoanStatus getStatus() {
        return status;
    }
}

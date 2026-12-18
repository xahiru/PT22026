package com.smartlib.service;

import com.smartlib.config.LoanProperties;
import com.smartlib.dto.common.PageResponse;
import com.smartlib.dto.loan.LoanResponse;
import com.smartlib.entity.Book;
import com.smartlib.entity.Loan;
import com.smartlib.entity.LoanStatus;
import com.smartlib.entity.User;
import com.smartlib.exception.ConflictException;
import com.smartlib.exception.ResourceNotFoundException;
import com.smartlib.repository.BookRepository;
import com.smartlib.repository.LoanRepository;
import com.smartlib.repository.LoanSpecifications;
import com.smartlib.repository.UserRepository;
import com.smartlib.security.UserPrincipal;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Instant;

/**
 * Borrow and return. Each runs in one transaction holding a row lock on the book (and, for
 * returns, the loan first), so the last copy can't be lent twice and a loan can't be returned twice.
 * Lock order is always loan then book, and borrowing locks only the book, so there is no deadlock cycle.
 */
@Service
public class LoanService {

    private final LoanRepository loans;
    private final BookRepository books;
    private final UserRepository users;
    private final LoanProperties properties;
    private final Clock clock;

    public LoanService(LoanRepository loans, BookRepository books, UserRepository users,
                       LoanProperties properties, Clock clock) {
        this.loans = loans;
        this.books = books;
        this.users = users;
        this.properties = properties;
        this.clock = clock;
    }

    @Transactional
    public LoanResponse borrow(UserPrincipal principal, Long bookId) {
        Book book = books.findByIdForUpdate(bookId)
                .filter(b -> !b.isArchived())
                .orElseThrow(() -> new ResourceNotFoundException("Book", bookId));
        if (loans.existsByUserIdAndBookIdAndStatus(principal.getId(), bookId, LoanStatus.ACTIVE)) {
            throw new ConflictException("You already have an active loan for this book");
        }
        if (book.getAvailableCopies() <= 0) {
            throw new ConflictException("No copies of this book are currently available");
        }
        User user = users.findById(principal.getId())
                .orElseThrow(() -> new ResourceNotFoundException("User", principal.getId()));

        book.checkOutCopy();
        Instant now = clock.instant();
        Loan loan = loans.save(new Loan(user, book, now, now.plus(properties.duration())));
        return LoanResponse.from(loan, now);
    }

    /**
     * A user may return only their own loans; an administrator may return any loan. Someone else's
     * loan is reported as not found rather than forbidden, so loan ids can't be probed.
     */
    @Transactional
    public LoanResponse returnLoan(UserPrincipal principal, Long loanId) {
        Loan loan = loans.findByIdForUpdate(loanId)
                .filter(l -> principal.isAdmin() || l.getUser().getId().equals(principal.getId()))
                .orElseThrow(() -> new ResourceNotFoundException("Loan", loanId));
        if (loan.isReturned()) {
            throw new ConflictException("This loan has already been returned");
        }
        Book book = books.findByIdForUpdate(loan.getBook().getId())
                .orElseThrow(() -> new ResourceNotFoundException("Book", loan.getBook().getId()));

        Instant now = clock.instant();
        loan.markReturned(now);
        book.returnCopy();
        return LoanResponse.from(loan, now);
    }

    @Transactional(readOnly = true)
    public PageResponse<LoanResponse> myLoans(UserPrincipal principal, LoanStatus status, Pageable pageable) {
        return search(principal.getId(), null, status, pageable);
    }

    @Transactional(readOnly = true)
    public PageResponse<LoanResponse> allLoans(Long userId, Long bookId, LoanStatus status, Pageable pageable) {
        return search(userId, bookId, status, pageable);
    }

    @Transactional(readOnly = true)
    public LoanResponse get(UserPrincipal principal, Long loanId) {
        Loan loan = loans.findById(loanId)
                .filter(l -> principal.isAdmin() || l.getUser().getId().equals(principal.getId()))
                .orElseThrow(() -> new ResourceNotFoundException("Loan", loanId));
        return LoanResponse.from(loan, clock.instant());
    }

    private PageResponse<LoanResponse> search(Long userId, Long bookId, LoanStatus status, Pageable pageable) {
        Instant now = clock.instant();
        var page = loans.findAll(LoanSpecifications.matching(userId, bookId, status, now), pageable);
        return PageResponse.of(page, loan -> LoanResponse.from(loan, now));
    }
}

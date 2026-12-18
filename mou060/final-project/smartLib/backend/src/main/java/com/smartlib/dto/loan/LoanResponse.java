package com.smartlib.dto.loan;

import com.smartlib.entity.Loan;
import com.smartlib.entity.LoanStatus;

import java.time.Instant;

public record LoanResponse(
        Long id,
        Long bookId,
        String bookTitle,
        String bookAuthor,
        Long userId,
        String userName,
        String userEmail,
        Instant borrowedAt,
        Instant dueAt,
        Instant returnedAt,
        LoanStatus status
) {

    public static LoanResponse from(Loan loan, Instant now) {
        var book = loan.getBook();
        var user = loan.getUser();
        return new LoanResponse(loan.getId(), book.getId(), book.getTitle(), book.getAuthor(), user.getId(),
                user.getName(), user.getEmail(), loan.getBorrowedAt(), loan.getDueAt(), loan.getReturnedAt(),
                loan.getEffectiveStatus(now));
    }
}

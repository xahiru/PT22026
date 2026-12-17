package com.smartlib.service;

import com.smartlib.dto.dashboard.DashboardSummary;
import com.smartlib.entity.LoanStatus;
import com.smartlib.entity.Role;
import com.smartlib.repository.BookRepository;
import com.smartlib.repository.LoanRepository;
import com.smartlib.repository.UserRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;

@Service
public class DashboardService {

    private final BookRepository books;
    private final LoanRepository loans;
    private final UserRepository users;
    private final Clock clock;

    public DashboardService(BookRepository books, LoanRepository loans, UserRepository users, Clock clock) {
        this.books = books;
        this.loans = loans;
        this.users = users;
        this.clock = clock;
    }

    @Transactional(readOnly = true)
    public DashboardSummary summary() {
        return new DashboardSummary(
                books.countByArchivedFalse(),
                books.countByArchivedFalseAndAvailableCopiesGreaterThan(0),
                books.sumTotalCopies(),
                books.sumAvailableCopies(),
                loans.countByStatus(LoanStatus.ACTIVE),
                loans.countByStatusAndDueAtBefore(LoanStatus.ACTIVE, clock.instant()),
                users.countByRole(Role.USER));
    }
}

package com.smartlib.loan;

import com.smartlib.entity.Book;
import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.exception.ConflictException;
import com.smartlib.security.UserPrincipal;
import com.smartlib.service.LoanService;
import com.smartlib.support.IntegrationTest;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

import static org.assertj.core.api.Assertions.assertThat;

/** Races real transactions against each other; no test-managed transaction wraps them. */
class LoanConcurrencyTest extends IntegrationTest {

    @Autowired
    private LoanService loanService;

    @Test
    void lastCopyIsLentExactlyOnceUnderConcurrentBorrows() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        List<UserPrincipal> borrowers = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            borrowers.add(UserPrincipal.from(createUser("u" + i + "@example.com", Role.USER)));
        }

        List<Boolean> outcomes = race(borrowers.stream()
                .map(p -> (Callable<Boolean>) () -> {
                    try {
                        loanService.borrow(p, book.getId());
                        return true;
                    } catch (ConflictException e) {
                        return false;
                    }
                }).toList());

        assertThat(outcomes).containsOnlyOnce(true);
        assertThat(loans.count()).isEqualTo(1);
        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isZero();
    }

    @Test
    void loanIsReturnedExactlyOnceUnderConcurrentReturns() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 2);
        User reader = createUser("reader@example.com", Role.USER);
        UserPrincipal principal = UserPrincipal.from(reader);
        Long loanId = loanService.borrow(principal, book.getId()).id();
        loanService.borrow(UserPrincipal.from(createUser("x@example.com", Role.USER)), book.getId());

        List<Callable<Boolean>> tasks = new ArrayList<>();
        for (int i = 0; i < 6; i++) {
            tasks.add(() -> {
                try {
                    loanService.returnLoan(principal, loanId);
                    return true;
                } catch (ConflictException e) {
                    return false;
                }
            });
        }

        assertThat(race(tasks)).containsOnlyOnce(true);
        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isEqualTo(1);
    }

    private static List<Boolean> race(List<Callable<Boolean>> tasks) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(tasks.size());
        CountDownLatch start = new CountDownLatch(1);
        try {
            List<Future<Boolean>> futures = new ArrayList<>();
            for (Callable<Boolean> task : tasks) {
                futures.add(pool.submit(() -> {
                    start.await();
                    return task.call();
                }));
            }
            start.countDown();
            List<Boolean> results = new ArrayList<>();
            for (Future<Boolean> f : futures) {
                results.add(f.get(30, TimeUnit.SECONDS));
            }
            return results;
        } finally {
            pool.shutdownNow();
        }
    }
}

package com.smartlib.loan;

import com.smartlib.entity.Book;
import com.smartlib.entity.Loan;
import com.smartlib.entity.LoanStatus;
import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.support.IntegrationTest;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;

import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;
import static org.hamcrest.Matchers.contains;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.patch;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class LoanIntegrationTest extends IntegrationTest {

    private User reader;
    private User other;
    private String readerToken;
    private String otherToken;
    private String adminToken;

    @BeforeEach
    void setUp() {
        reader = createUser("reader@example.com", Role.USER);
        other = createUser("other@example.com", Role.USER);
        readerToken = bearer(reader);
        otherToken = bearer(other);
        adminToken = bearer(createUser("admin@example.com", Role.ADMIN));
    }

    private Long borrow(String token, Book book) throws Exception {
        String body = mvc.perform(post("/api/v1/loans").header("Authorization", token)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", book.getId()))))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        return parse(body).get("id").asLong();
    }

    @Test
    void borrowingCreatesActiveLoanAndDecrementsCopies() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 2);

        String body = mvc.perform(post("/api/v1/loans").header("Authorization", readerToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", book.getId()))))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.bookId").value(book.getId()))
                .andExpect(jsonPath("$.bookTitle").value("Dune"))
                .andExpect(jsonPath("$.userId").value(reader.getId()))
                .andExpect(jsonPath("$.status").value("ACTIVE"))
                .andExpect(jsonPath("$.returnedAt").doesNotExist())
                .andReturn().getResponse().getContentAsString();

        var json = parse(body);
        Instant borrowed = Instant.parse(json.get("borrowedAt").asText());
        Instant due = Instant.parse(json.get("dueAt").asText());
        assertThat(Duration.between(borrowed, due)).isEqualTo(Duration.ofDays(14));
        assertThat(borrowed).isCloseTo(Instant.now(), within(1, ChronoUnit.MINUTES));
        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isEqualTo(1);
    }

    @Test
    void borrowingRequiresAuthentication() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        mvc.perform(post("/api/v1/loans").contentType(MediaType.APPLICATION_JSON)
                        .content(toJson(Map.of("bookId", book.getId()))))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void borrowingUnavailableBookIsRejected() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        borrow(otherToken, book);

        mvc.perform(post("/api/v1/loans").header("Authorization", readerToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", book.getId()))))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.message").value("No copies of this book are currently available"));
        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isZero();
        assertThat(loans.count()).isEqualTo(1);
    }

    @Test
    void borrowingSameBookTwiceIsRejected() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 3);
        borrow(readerToken, book);
        mvc.perform(post("/api/v1/loans").header("Authorization", readerToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", book.getId()))))
                .andExpect(status().isConflict());
    }

    @Test
    void borrowingMissingOrArchivedBookIs404() throws Exception {
        mvc.perform(post("/api/v1/loans").header("Authorization", readerToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", 999))))
                .andExpect(status().isNotFound());
        Book archived = createBook("Old", "Someone", "Mystery", 1);
        archived.setArchived(true);
        books.save(archived);
        mvc.perform(post("/api/v1/loans").header("Authorization", readerToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(Map.of("bookId", archived.getId()))))
                .andExpect(status().isNotFound());
    }

    @Test
    void borrowingValidatesBody() throws Exception {
        mvc.perform(post("/api/v1/loans").header("Authorization", readerToken)
                        .contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fieldErrors[0].field").value("bookId"));
    }

    @Test
    void returningLoanMarksItReturnedAndRestoresCopy() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        Long loanId = borrow(readerToken, book);

        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", readerToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("RETURNED"))
                .andExpect(jsonPath("$.returnedAt").isNotEmpty());

        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isEqualTo(1);
        assertThat(loans.findById(loanId).orElseThrow().getStatus()).isEqualTo(LoanStatus.RETURNED);
    }

    @Test
    void returningTwiceIsRejectedAndCopiesIncreaseOnlyOnce() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 2);
        Long loanId = borrow(readerToken, book);
        borrow(otherToken, book);

        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", readerToken))
                .andExpect(status().isOk());
        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", readerToken))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.message").value("This loan has already been returned"));

        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isEqualTo(1);
    }

    @Test
    void userCannotReturnOrViewAnotherUsersLoan() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        Long loanId = borrow(readerToken, book);

        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", otherToken))
                .andExpect(status().isNotFound());
        mvc.perform(get("/api/v1/loans/" + loanId).header("Authorization", otherToken))
                .andExpect(status().isNotFound());
        assertThat(loans.findById(loanId).orElseThrow().isReturned()).isFalse();
        assertThat(books.findById(book.getId()).orElseThrow().getAvailableCopies()).isZero();
    }

    @Test
    void adminCanReturnAnyLoan() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        Long loanId = borrow(readerToken, book);
        mvc.perform(patch("/api/v1/loans/" + loanId + "/return").header("Authorization", adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("RETURNED"));
    }

    @Test
    void myLoansShowsOnlyOwnLoansWithStatusFilter() throws Exception {
        Book dune = createBook("Dune", "Frank Herbert", "Science Fiction", 2);
        Book it = createBook("It", "Stephen King", "Horror", 2);
        Long duneLoan = borrow(readerToken, dune);
        borrow(readerToken, it);
        borrow(otherToken, dune);
        mvc.perform(patch("/api/v1/loans/" + duneLoan + "/return").header("Authorization", readerToken))
                .andExpect(status().isOk());

        mvc.perform(get("/api/v1/loans/my").header("Authorization", readerToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalElements").value(2));
        mvc.perform(get("/api/v1/loans/my").param("status", "ACTIVE").header("Authorization", readerToken))
                .andExpect(jsonPath("$.content[*].bookTitle", contains("It")));
        mvc.perform(get("/api/v1/loans/my").param("status", "RETURNED").header("Authorization", readerToken))
                .andExpect(jsonPath("$.content[*].bookTitle", contains("Dune")));
    }

    @Test
    void overdueStatusIsDerivedFromDueDate() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        book.checkOutCopy();
        books.save(book);
        Instant borrowed = Instant.now().minus(20, ChronoUnit.DAYS);
        loans.save(new Loan(reader, book, borrowed, borrowed.plus(14, ChronoUnit.DAYS)));

        mvc.perform(get("/api/v1/loans/my").header("Authorization", readerToken))
                .andExpect(jsonPath("$.content[0].status").value("OVERDUE"));
        mvc.perform(get("/api/v1/loans/my").param("status", "OVERDUE").header("Authorization", readerToken))
                .andExpect(jsonPath("$.totalElements").value(1));
        mvc.perform(get("/api/v1/loans/my").param("status", "ACTIVE").header("Authorization", readerToken))
                .andExpect(jsonPath("$.totalElements").value(0));
    }

    @Test
    void onlyAdminCanListAllLoans() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 3);
        borrow(readerToken, book);
        borrow(otherToken, book);

        mvc.perform(get("/api/v1/loans").header("Authorization", readerToken))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/v1/loans").header("Authorization", adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalElements").value(2));
        mvc.perform(get("/api/v1/loans").param("userId", other.getId().toString())
                        .header("Authorization", adminToken))
                .andExpect(jsonPath("$.content[*].userEmail", contains("other@example.com")));
    }
}

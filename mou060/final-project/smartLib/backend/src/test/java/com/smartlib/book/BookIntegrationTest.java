package com.smartlib.book;

import com.smartlib.entity.Book;
import com.smartlib.entity.Loan;
import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.support.IntegrationTest;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.HashMap;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.contains;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class BookIntegrationTest extends IntegrationTest {

    private String adminToken;
    private String userToken;
    private User reader;

    @BeforeEach
    void setUp() {
        adminToken = bearer(createUser("admin@example.com", Role.ADMIN));
        reader = createUser("reader@example.com", Role.USER);
        userToken = bearer(reader);
    }

    private Map<String, Object> validBook() {
        Map<String, Object> body = new HashMap<>();
        body.put("title", "The Hobbit");
        body.put("author", "J. R. R. Tolkien");
        body.put("description", "A hobbit goes on an adventure.");
        body.put("isbn", "978-0-306-40615-7");
        body.put("publicationYear", 1937);
        body.put("genre", "Fantasy");
        body.put("predictedGenre", "Fantasy");
        body.put("totalCopies", 3);
        return body;
    }

    @Test
    void adminCreatesBookWithAllCopiesAvailable() throws Exception {
        mvc.perform(post("/api/v1/books").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(validBook())))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").isNumber())
                .andExpect(jsonPath("$.isbn").value("9780306406157"))
                .andExpect(jsonPath("$.totalCopies").value(3))
                .andExpect(jsonPath("$.availableCopies").value(3))
                .andExpect(jsonPath("$.available").value(true));
        assertThat(books.count()).isEqualTo(1);
    }

    @Test
    void savedPredictionConfidenceIsVisibleToReaders() throws Exception {
        Map<String, Object> body = validBook();
        body.put("predictedGenreConfidence", 0.87);

        String response = mvc.perform(post("/api/v1/books").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(body)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.predictedGenreConfidence").value(0.87))
                .andReturn().getResponse().getContentAsString();
        long bookId = parse(response).get("id").asLong();

        mvc.perform(get("/api/v1/books/" + bookId).header("Authorization", userToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.predictedGenre").value("Fantasy"))
                .andExpect(jsonPath("$.predictedGenreConfidence").value(0.87));
    }

    @Test
    void createRejectsPredictionConfidenceOutsideModelRange() throws Exception {
        Map<String, Object> body = validBook();
        body.put("predictedGenreConfidence", 1.01);

        mvc.perform(post("/api/v1/books").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(body)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fieldErrors.length()").value(1));
    }

    @Test
    void createRequiresAdmin() throws Exception {
        mvc.perform(post("/api/v1/books").header("Authorization", userToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(validBook())))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/v1/books")
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(validBook())))
                .andExpect(status().isUnauthorized());
        assertThat(books.count()).isZero();
    }

    @Test
    void createValidatesFields() throws Exception {
        Map<String, Object> body = validBook();
        body.put("title", " ");
        body.put("author", "");
        body.put("totalCopies", -1);
        body.put("isbn", "123");
        mvc.perform(post("/api/v1/books").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(body)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fieldErrors.length()").value(4));
    }

    @Test
    void createRejectsAvailableAboveTotal() throws Exception {
        Map<String, Object> body = validBook();
        body.put("availableCopies", 5);
        mvc.perform(post("/api/v1/books").header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(body)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fieldErrors[0].message").value("Available copies cannot exceed total copies"));
    }

    @Test
    void anyoneCanBrowseAndSearchBooks() throws Exception {
        createBook("Dune", "Frank Herbert", "Science Fiction", 2);
        createBook("Foundation", "Isaac Asimov", "Science Fiction", 0);
        createBook("The Shining", "Stephen King", "Horror", 1);

        mvc.perform(get("/api/v1/books"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalElements").value(3))
                .andExpect(jsonPath("$.content[*].title", contains("Dune", "Foundation", "The Shining")));

        mvc.perform(get("/api/v1/books").param("title", "dun"))
                .andExpect(jsonPath("$.content[*].title", contains("Dune")));
        mvc.perform(get("/api/v1/books").param("author", "KING"))
                .andExpect(jsonPath("$.content[*].title", contains("The Shining")));
        mvc.perform(get("/api/v1/books").param("q", "asimov"))
                .andExpect(jsonPath("$.content[*].title", contains("Foundation")));
        mvc.perform(get("/api/v1/books").param("genre", "science fiction").param("available", "true"))
                .andExpect(jsonPath("$.content[*].title", contains("Dune")));
        mvc.perform(get("/api/v1/books").param("available", "false"))
                .andExpect(jsonPath("$.content[*].title", contains("Foundation")));
        mvc.perform(get("/api/v1/books").param("size", "1").param("page", "1"))
                .andExpect(jsonPath("$.content[*].title", contains("Foundation")))
                .andExpect(jsonPath("$.totalPages").value(3));
        mvc.perform(get("/api/v1/books/genres"))
                .andExpect(jsonPath("$", contains("Horror", "Science Fiction")));
    }

    @Test
    void searchTreatsWildcardsLiterally() throws Exception {
        createBook("100% Love", "A", "Romance novel", 1);
        createBook("Plain", "B", "Romance novel", 1);
        mvc.perform(get("/api/v1/books").param("title", "%"))
                .andExpect(jsonPath("$.content[*].title", contains("100% Love")));
    }

    @Test
    void unknownSortPropertyIsBadRequest() throws Exception {
        mvc.perform(get("/api/v1/books").param("sort", "password"))
                .andExpect(status().isBadRequest());
    }

    @Test
    void getByIdReturns404ForMissingBook() throws Exception {
        mvc.perform(get("/api/v1/books/999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.message").value("Book with id 999 was not found"));
    }

    @Test
    void adminUpdatesBookKeepingCopiesOnLoan() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 3);
        book.checkOutCopy();
        books.save(book);

        Map<String, Object> body = validBook();
        body.put("title", "Dune (Revised)");
        body.put("totalCopies", 5);
        body.put("availableCopies", 5); // ignored on update: one copy is out
        mvc.perform(put("/api/v1/books/" + book.getId()).header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(body)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.title").value("Dune (Revised)"))
                .andExpect(jsonPath("$.totalCopies").value(5))
                .andExpect(jsonPath("$.availableCopies").value(4));
    }

    @Test
    void updateCannotDropTotalBelowCopiesOnLoan() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 2);
        book.checkOutCopy();
        book.checkOutCopy();
        books.save(book);

        Map<String, Object> body = validBook();
        body.put("totalCopies", 1);
        mvc.perform(put("/api/v1/books/" + book.getId()).header("Authorization", adminToken)
                        .contentType(MediaType.APPLICATION_JSON).content(toJson(body)))
                .andExpect(status().isConflict());
    }

    @Test
    void deleteRemovesBookWithoutHistory() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        mvc.perform(delete("/api/v1/books/" + book.getId()).header("Authorization", adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.result").value("DELETED"));
        assertThat(books.existsById(book.getId())).isFalse();
    }

    @Test
    void deleteArchivesBookWithLoanHistoryAndHidesIt() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        Loan loan = new Loan(reader, book, Instant.now().minus(3, ChronoUnit.DAYS), Instant.now());
        loan.markReturned(Instant.now());
        loans.save(loan);

        mvc.perform(delete("/api/v1/books/" + book.getId()).header("Authorization", adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.result").value("ARCHIVED"));

        assertThat(books.findById(book.getId()).orElseThrow().isArchived()).isTrue();
        assertThat(loans.count()).isEqualTo(1);
        mvc.perform(get("/api/v1/books/" + book.getId())).andExpect(status().isNotFound());
        mvc.perform(get("/api/v1/books")).andExpect(jsonPath("$.totalElements").value(0));
        mvc.perform(get("/api/v1/books").param("includeArchived", "true"))
                .andExpect(jsonPath("$.totalElements").value(0));
        mvc.perform(get("/api/v1/books").param("includeArchived", "true").header("Authorization", adminToken))
                .andExpect(jsonPath("$.totalElements").value(1));
        mvc.perform(get("/api/v1/books/" + book.getId()).header("Authorization", adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.archived").value(true));
    }

    @Test
    void deleteRefusesBookWithActiveLoan() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        book.checkOutCopy();
        books.save(book);
        loans.save(new Loan(reader, book, Instant.now(), Instant.now().plus(14, ChronoUnit.DAYS)));

        mvc.perform(delete("/api/v1/books/" + book.getId()).header("Authorization", adminToken))
                .andExpect(status().isConflict());
        assertThat(books.findById(book.getId()).orElseThrow().isArchived()).isFalse();
    }

    @Test
    void deleteRequiresAdmin() throws Exception {
        Book book = createBook("Dune", "Frank Herbert", "Science Fiction", 1);
        mvc.perform(delete("/api/v1/books/" + book.getId()).header("Authorization", userToken))
                .andExpect(status().isForbidden());
        assertThat(books.existsById(book.getId())).isTrue();
    }
}

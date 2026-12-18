package com.smartlib.support;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartlib.entity.Book;
import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.repository.BookRepository;
import com.smartlib.repository.LoanRepository;
import com.smartlib.repository.UserRepository;
import com.smartlib.security.JwtService;
import com.smartlib.security.UserPrincipal;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

/** Full application context with MockMvc against an in-memory H2 database in PostgreSQL mode. */
@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
public abstract class IntegrationTest {

    @Autowired
    protected MockMvc mvc;
    @Autowired
    protected ObjectMapper json;
    @Autowired
    protected UserRepository users;
    @Autowired
    protected BookRepository books;
    @Autowired
    protected LoanRepository loans;
    @Autowired
    protected PasswordEncoder passwordEncoder;
    @Autowired
    protected JwtService jwtService;

    @BeforeEach
    void cleanDatabase() {
        loans.deleteAll();
        books.deleteAll();
        users.deleteAll();
    }

    protected User createUser(String email, Role role) {
        return users.save(new User("Test " + role, email, passwordEncoder.encode("Password123"), role));
    }

    protected String bearer(User user) {
        return "Bearer " + jwtService.issue(UserPrincipal.from(user)).token();
    }

    protected Book createBook(String title, String author, String genre, int copies) {
        Book book = new Book();
        book.setTitle(title);
        book.setAuthor(author);
        book.setDescription("Description of " + title);
        book.setGenre(genre);
        book.setTotalCopies(copies);
        book.setAvailableCopies(copies);
        return books.save(book);
    }

    protected String toJson(Object value) throws Exception {
        return json.writeValueAsString(value);
    }

    protected JsonNode parse(String body) throws Exception {
        return json.readTree(body);
    }
}

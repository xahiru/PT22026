package com.smartlib.dashboard;

import com.smartlib.entity.Book;
import com.smartlib.entity.Loan;
import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.support.IntegrationTest;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.temporal.ChronoUnit;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class DashboardIntegrationTest extends IntegrationTest {

    @Test
    void summaryIsComputedFromDatabase() throws Exception {
        User admin = createUser("admin@example.com", Role.ADMIN);
        User a = createUser("a@example.com", Role.USER);
        createUser("b@example.com", Role.USER);

        Book dune = createBook("Dune", "Frank Herbert", "Science Fiction", 2);
        Book it = createBook("It", "Stephen King", "Horror", 1);
        Book archived = createBook("Old", "Someone", "Mystery", 4);
        archived.setArchived(true);
        books.save(archived);

        dune.checkOutCopy();
        it.checkOutCopy();
        books.save(dune);
        books.save(it);
        Instant now = Instant.now();
        loans.save(new Loan(a, dune, now, now.plus(14, ChronoUnit.DAYS)));
        loans.save(new Loan(a, it, now.minus(20, ChronoUnit.DAYS), now.minus(6, ChronoUnit.DAYS)));

        mvc.perform(get("/api/v1/dashboard/summary").header("Authorization", bearer(admin)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalBooks").value(2))
                .andExpect(jsonPath("$.availableBooks").value(1))
                .andExpect(jsonPath("$.totalCopies").value(3))
                .andExpect(jsonPath("$.availableCopies").value(1))
                .andExpect(jsonPath("$.activeLoans").value(2))
                .andExpect(jsonPath("$.overdueLoans").value(1))
                .andExpect(jsonPath("$.registeredUsers").value(2));
    }

    @Test
    void dashboardAndUserListAreAdminOnly() throws Exception {
        String userToken = bearer(createUser("a@example.com", Role.USER));
        mvc.perform(get("/api/v1/dashboard/summary").header("Authorization", userToken))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/v1/users").header("Authorization", userToken))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/v1/dashboard/summary")).andExpect(status().isUnauthorized());
    }

    @Test
    void adminListsUsersWithoutPasswords() throws Exception {
        User admin = createUser("admin@example.com", Role.ADMIN);
        createUser("a@example.com", Role.USER);
        mvc.perform(get("/api/v1/users").header("Authorization", bearer(admin)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalElements").value(2))
                .andExpect(jsonPath("$.content[0].password").doesNotExist());
    }

    @Test
    void healthEndpointIsPublic() throws Exception {
        mvc.perform(get("/actuator/health"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("UP"));
    }
}

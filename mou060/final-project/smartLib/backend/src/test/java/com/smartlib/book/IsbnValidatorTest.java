package com.smartlib.book;

import com.smartlib.validation.IsbnValidator;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static org.assertj.core.api.Assertions.assertThat;

class IsbnValidatorTest {

    private final IsbnValidator validator = new IsbnValidator();

    @ParameterizedTest
    @ValueSource(strings = {"978-0-306-40615-7", "9780306406157", "0-306-40615-2", "080442957X", "080442957x", ""})
    void acceptsValidIsbns(String isbn) {
        assertThat(validator.isValid(isbn, null)).isTrue();
    }

    @ParameterizedTest
    @ValueSource(strings = {"978-0-306-40615-8", "0-306-40615-3", "12345", "abcdefghij", "1234567890123"})
    void rejectsInvalidIsbns(String isbn) {
        assertThat(validator.isValid(isbn, null)).isFalse();
    }
}

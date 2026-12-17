package com.smartlib.validation;

import jakarta.validation.ConstraintValidator;
import jakarta.validation.ConstraintValidatorContext;

public class IsbnValidator implements ConstraintValidator<Isbn, String> {

    @Override
    public boolean isValid(String value, ConstraintValidatorContext context) {
        if (value == null || value.isBlank()) {
            return true;
        }
        return isValidIsbn(normalize(value));
    }

    /** Removes hyphens and spaces and upper-cases a trailing x. */
    public static String normalize(String isbn) {
        return isbn.replaceAll("[\\s-]", "").toUpperCase();
    }

    public static boolean isValidIsbn(String isbn) {
        if (isbn.matches("\\d{9}[\\dX]")) {
            int sum = 0;
            for (int i = 0; i < 10; i++) {
                char c = isbn.charAt(i);
                int digit = c == 'X' ? 10 : c - '0';
                sum += digit * (10 - i);
            }
            return sum % 11 == 0;
        }
        if (isbn.matches("97[89]\\d{10}")) {
            int sum = 0;
            for (int i = 0; i < 13; i++) {
                int digit = isbn.charAt(i) - '0';
                sum += i % 2 == 0 ? digit : digit * 3;
            }
            return sum % 10 == 0;
        }
        return false;
    }
}

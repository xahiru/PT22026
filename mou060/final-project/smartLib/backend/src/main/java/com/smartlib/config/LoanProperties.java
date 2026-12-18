package com.smartlib.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

/** Borrowing period, e.g. P14D. Agreed with the group as a configurable rule, not a hard requirement. */
@ConfigurationProperties(prefix = "smartlib.loans")
public record LoanProperties(Duration duration) {

    public LoanProperties {
        if (duration == null || duration.isNegative() || duration.isZero()) {
            duration = Duration.ofDays(14);
        }
    }
}

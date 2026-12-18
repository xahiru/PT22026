package com.smartlib.entity;

/**
 * Loan lifecycle. Only {@link #ACTIVE} and {@link #RETURNED} are stored; {@link #OVERDUE}
 * is derived for active loans whose due date has passed, so it can never go stale.
 */
public enum LoanStatus {
    ACTIVE,
    RETURNED,
    OVERDUE
}

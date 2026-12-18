package com.smartlib.dto.dashboard;

/**
 * Live figures computed from the database.
 *
 * @param totalBooks      catalogue titles (archived excluded)
 * @param availableBooks  titles with at least one copy on the shelf
 * @param totalCopies     physical copies across all titles
 * @param availableCopies copies currently on the shelf
 * @param activeLoans     loans not yet returned (overdue included)
 * @param overdueLoans    loans not yet returned and past their due date
 * @param registeredUsers accounts with the USER role
 */
public record DashboardSummary(long totalBooks, long availableBooks, long totalCopies, long availableCopies,
                               long activeLoans, long overdueLoans, long registeredUsers) {
}

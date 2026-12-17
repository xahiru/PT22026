package com.smartlib.controller;

import com.smartlib.dto.common.PageResponse;
import com.smartlib.dto.loan.LoanRequest;
import com.smartlib.dto.loan.LoanResponse;
import com.smartlib.entity.LoanStatus;
import com.smartlib.security.UserPrincipal;
import com.smartlib.service.LoanService;
import jakarta.validation.Valid;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/loans")
public class LoanController {

    private final LoanService loanService;

    public LoanController(LoanService loanService) {
        this.loanService = loanService;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public LoanResponse borrow(@Valid @RequestBody LoanRequest request,
                               @AuthenticationPrincipal UserPrincipal principal) {
        return loanService.borrow(principal, request.bookId());
    }

    /** Current user's loans, newest first. History = all statuses; filter with ?status=. */
    @GetMapping("/my")
    public PageResponse<LoanResponse> myLoans(
            @RequestParam(required = false) LoanStatus status,
            @PageableDefault(size = 20, sort = "borrowedAt", direction = Sort.Direction.DESC) Pageable pageable,
            @AuthenticationPrincipal UserPrincipal principal) {
        return loanService.myLoans(principal, status, pageable);
    }

    /** All loans (ADMIN, enforced in SecurityConfig). */
    @GetMapping
    public PageResponse<LoanResponse> allLoans(
            @RequestParam(required = false) Long userId,
            @RequestParam(required = false) Long bookId,
            @RequestParam(required = false) LoanStatus status,
            @PageableDefault(size = 20, sort = "borrowedAt", direction = Sort.Direction.DESC) Pageable pageable) {
        return loanService.allLoans(userId, bookId, status, pageable);
    }

    @GetMapping("/{id}")
    public LoanResponse get(@PathVariable Long id, @AuthenticationPrincipal UserPrincipal principal) {
        return loanService.get(principal, id);
    }

    @PatchMapping("/{id}/return")
    public LoanResponse returnLoan(@PathVariable Long id, @AuthenticationPrincipal UserPrincipal principal) {
        return loanService.returnLoan(principal, id);
    }
}

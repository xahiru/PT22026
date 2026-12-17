package com.smartlib.controller;

import com.smartlib.dto.book.BookRequest;
import com.smartlib.dto.book.BookResponse;
import com.smartlib.dto.book.BookSearchCriteria;
import com.smartlib.dto.common.PageResponse;
import com.smartlib.dto.ml.GenrePredictionRequest;
import com.smartlib.dto.ml.GenrePredictionResponse;
import com.smartlib.security.UserPrincipal;
import com.smartlib.service.BookService;
import com.smartlib.service.GenrePredictionService;
import jakarta.validation.Valid;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/books")
public class BookController {

    private final BookService bookService;
    private final GenrePredictionService genrePredictionService;

    public BookController(BookService bookService, GenrePredictionService genrePredictionService) {
        this.bookService = bookService;
        this.genrePredictionService = genrePredictionService;
    }

    @GetMapping
    public PageResponse<BookResponse> list(
            @RequestParam(required = false) String q,
            @RequestParam(required = false) String title,
            @RequestParam(required = false) String author,
            @RequestParam(required = false) String genre,
            @RequestParam(required = false) Boolean available,
            @RequestParam(defaultValue = "false") boolean includeArchived,
            @PageableDefault(size = 20, sort = "title", direction = Sort.Direction.ASC) Pageable pageable,
            @AuthenticationPrincipal UserPrincipal principal) {
        boolean admin = principal != null && principal.isAdmin();
        var criteria = new BookSearchCriteria(q, title, author, genre, available, admin && includeArchived);
        return bookService.search(criteria, pageable);
    }

    /**
     * Suggests a genre from the ML service (ADMIN). 503 when the service is down or slow: the admin
     * then types the genre manually. Save the returned genre and confidence with the book to show it
     * in the catalogue.
     */
    @PostMapping("/predict-genre")
    public GenrePredictionResponse predictGenre(@Valid @RequestBody GenrePredictionRequest request) {
        return genrePredictionService.predict(request);
    }

    @GetMapping("/genres")
    public List<String> genres() {
        return bookService.genres();
    }

    @GetMapping("/{id}")
    public BookResponse get(@PathVariable Long id, @AuthenticationPrincipal UserPrincipal principal) {
        return bookService.get(id, principal != null && principal.isAdmin());
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public BookResponse create(@Valid @RequestBody BookRequest request) {
        return bookService.create(request);
    }

    @PutMapping("/{id}")
    public BookResponse update(@PathVariable Long id, @Valid @RequestBody BookRequest request) {
        return bookService.update(id, request);
    }

    /** 200 with {"id":..,"result":"DELETED"|"ARCHIVED"} so the UI can tell the admin what happened. */
    @DeleteMapping("/{id}")
    public ResponseEntity<Map<String, Object>> delete(@PathVariable Long id) {
        boolean deleted = bookService.delete(id);
        return ResponseEntity.ok(Map.of("id", id, "result", deleted ? "DELETED" : "ARCHIVED"));
    }

    @PatchMapping("/{id}/restore")
    public BookResponse restore(@PathVariable Long id) {
        return bookService.restore(id);
    }
}

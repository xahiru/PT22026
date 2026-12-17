package com.smartlib.service;

import com.smartlib.dto.book.BookRequest;
import com.smartlib.dto.book.BookResponse;
import com.smartlib.dto.book.BookSearchCriteria;
import com.smartlib.dto.common.PageResponse;
import com.smartlib.entity.Book;
import com.smartlib.entity.LoanStatus;
import com.smartlib.exception.ConflictException;
import com.smartlib.exception.ResourceNotFoundException;
import com.smartlib.repository.BookRepository;
import com.smartlib.repository.BookSpecifications;
import com.smartlib.repository.LoanRepository;
import com.smartlib.validation.IsbnValidator;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.List;

@Service
public class BookService {

    private final BookRepository books;
    private final LoanRepository loans;

    public BookService(BookRepository books, LoanRepository loans) {
        this.books = books;
        this.loans = loans;
    }

    @Transactional(readOnly = true)
    public PageResponse<BookResponse> search(BookSearchCriteria criteria, Pageable pageable) {
        return PageResponse.of(books.findAll(BookSpecifications.matching(criteria), pageable), BookResponse::from);
    }

    /** Archived books are visible to administrators only; for everyone else they don't exist. */
    @Transactional(readOnly = true)
    public BookResponse get(Long id, boolean admin) {
        Book book = books.findById(id)
                .filter(b -> admin || !b.isArchived())
                .orElseThrow(() -> new ResourceNotFoundException("Book", id));
        return BookResponse.from(book);
    }

    @Transactional(readOnly = true)
    public List<String> genres() {
        return books.findDistinctGenres();
    }

    @Transactional
    public BookResponse create(BookRequest request) {
        Book book = new Book();
        apply(book, request);
        book.setTotalCopies(request.totalCopies());
        book.setAvailableCopies(request.availableCopies() != null ? request.availableCopies() : request.totalCopies());
        return BookResponse.from(books.save(book));
    }

    /**
     * Locks the row so the copy arithmetic can't interleave with a borrow or return. Copies on loan
     * stay on loan: the new total must cover them, and available = new total - on loan.
     */
    @Transactional
    public BookResponse update(Long id, BookRequest request) {
        Book book = books.findByIdForUpdate(id).orElseThrow(() -> new ResourceNotFoundException("Book", id));
        int onLoan = book.getBorrowedCopies();
        if (request.totalCopies() < onLoan) {
            throw new ConflictException("Total copies cannot be lower than the " + onLoan
                    + " copies currently on loan");
        }
        apply(book, request);
        book.setTotalCopies(request.totalCopies());
        book.setAvailableCopies(request.totalCopies() - onLoan);
        return BookResponse.from(book);
    }

    /**
     * A book with no loan history is deleted. A book with history is archived instead, so past loans
     * keep a valid foreign key. A book with copies still out on loan can't be removed at all.
     *
     * @return true if deleted, false if archived
     */
    @Transactional
    public boolean delete(Long id) {
        Book book = books.findByIdForUpdate(id).orElseThrow(() -> new ResourceNotFoundException("Book", id));
        if (loans.existsByBookIdAndStatus(id, LoanStatus.ACTIVE)) {
            throw new ConflictException("Book has active loans and cannot be removed until they are returned");
        }
        if (loans.existsByBookId(id)) {
            book.setArchived(true);
            return false;
        }
        books.delete(book);
        return true;
    }

    @Transactional
    public BookResponse restore(Long id) {
        Book book = books.findByIdForUpdate(id).orElseThrow(() -> new ResourceNotFoundException("Book", id));
        book.setArchived(false);
        return BookResponse.from(book);
    }

    private static void apply(Book book, BookRequest r) {
        book.setTitle(r.title().trim());
        book.setAuthor(r.author().trim());
        book.setDescription(blankToNull(r.description()));
        book.setIsbn(StringUtils.hasText(r.isbn()) ? IsbnValidator.normalize(r.isbn()) : null);
        book.setPublicationYear(r.publicationYear());
        book.setGenre(blankToNull(r.genre()));
        book.setPredictedGenre(blankToNull(r.predictedGenre()));
        book.setPredictedGenreConfidence(r.predictedGenreConfidence());
    }

    private static String blankToNull(String value) {
        return StringUtils.hasText(value) ? value.trim() : null;
    }
}

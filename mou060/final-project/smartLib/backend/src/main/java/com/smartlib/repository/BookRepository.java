package com.smartlib.repository;

import com.smartlib.entity.Book;
import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface BookRepository extends JpaRepository<Book, Long>, JpaSpecificationExecutor<Book> {

    /** Row-level write lock so concurrent borrows/returns of one book are serialised. */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select b from Book b where b.id = :id")
    Optional<Book> findByIdForUpdate(@Param("id") Long id);

    long countByArchivedFalse();

    long countByArchivedFalseAndAvailableCopiesGreaterThan(int copies);

    @Query("select distinct b.genre from Book b where b.archived = false and b.genre is not null order by b.genre")
    List<String> findDistinctGenres();

    @Query("select coalesce(sum(b.availableCopies), 0) from Book b where b.archived = false")
    long sumAvailableCopies();

    @Query("select coalesce(sum(b.totalCopies), 0) from Book b where b.archived = false")
    long sumTotalCopies();
}

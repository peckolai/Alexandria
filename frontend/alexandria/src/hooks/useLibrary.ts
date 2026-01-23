import { useState, useCallback } from '@lynx-js/react';
import type { Book } from '../types/Book';

export const useLibrary = (initialBooks: Book[] = []) => {
  const [books, setBooks] = useState<Book[]>(initialBooks);

  const addBook = useCallback((book: Book) => {
    setBooks((prev) => [...prev, book]);
  }, []);

  const removeBook = useCallback((bookId: string) => {
    setBooks((prev) => prev.filter((book) => book.id !== bookId));
  }, []);

  const updateBook = useCallback((bookId: string, updates: Partial<Book>) => {
    setBooks((prev) =>
      prev.map((book) =>
        book.id === bookId ? { ...book, ...updates } : book
      )
    );
  }, []);

  const toggleBookStatus = useCallback((bookId: string) => {
    setBooks((prev) =>
      prev.map((book) => {
        if (book.id !== bookId) return book;
        
        const newStatus = book.status === 'available' ? 'borrowed' : 'available';
        return { ...book, status: newStatus };
      })
    );
  }, []);

  const setBookStatus = useCallback((bookId: string, status: Book['status']) => {
    setBooks((prev) =>
      prev.map((book) =>
        book.id === bookId ? { ...book, status } : book
      )
    );
  }, []);

  const getBookById = useCallback((bookId: string) => {
    return books.find((book) => book.id === bookId);
  }, [books]);

  const getBooksByStatus = useCallback((status: Book['status']) => {
    return books.filter((book) => book.status === status);
  }, [books]);

  return {
    books,
    addBook,
    removeBook,
    updateBook,
    toggleBookStatus,
    setBookStatus,
    getBookById,
    getBooksByStatus,
  };
};

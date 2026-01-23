import { useMemo, useState } from '@lynx-js/react';
import type { Book } from '../types/Book';

export const useBookSearch = (books: Book[]) => {
  const [searchQuery, setSearchQuery] = useState('');

  const filteredBooks = useMemo(() => {
    if (!searchQuery.trim()) {
      return books;
    }

    const lowerQuery = searchQuery.toLowerCase();
    return books.filter(
      (book) =>
        book.title.toLowerCase().includes(lowerQuery) ||
        book.author.toLowerCase().includes(lowerQuery)
    );
  }, [books, searchQuery]);

  return {
    searchQuery,
    setSearchQuery,
    filteredBooks,
  };
};

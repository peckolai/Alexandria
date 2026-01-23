import type { Book } from '../types/Book';
import { BookCard } from './BookCard';

interface BookGridProps {
  books: Book[];
}

export const BookGrid = ({ books }: BookGridProps) => {
  return (
    <view className="BookGrid">
      {books.map((book) => (
        <BookCard key={book.id} book={book} />
      ))}
    </view>
  );
};

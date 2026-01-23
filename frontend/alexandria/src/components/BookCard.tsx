import type { Book } from '../types/Book';

interface BookCardProps {
  book: Book;
}

export const BookCard = ({ book }: BookCardProps) => {
  const statusClass = {
    available: 'StatusAvailable',
    borrowed: 'StatusBorrowed',
    reserved: 'StatusReserved',
  };

  return (
    <view className="single-card" user-interaction-enabled={false}>
        { 
          (book.coverUrl && book.coverUrl !== '/placeholder-book-cover.jpg') ?
          <image src={book.coverUrl} className="BookCover" user-interaction-enabled={false}/> :
          <view className="BookCoverPlaceholder" user-interaction-enabled={false}>
            <text className="PlaceholderText">Cover</text>
          </view>
        }
      <view className="BookInfo" user-interaction-enabled={false}>
        <text className="BookTitle" user-interaction-enabled={false}>
          {book.title}
        </text>
        <text className="BookAuthor" user-interaction-enabled={false}>{book.author}</text>
        <text className={`BookStatus ${statusClass[book.status]}`} user-interaction-enabled={false}>
          {book.status.charAt(0).toUpperCase() + book.status.slice(1)}
        </text>
      </view>
    </view>
  );
};
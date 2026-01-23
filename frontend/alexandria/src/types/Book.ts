export interface Book {
  id: string; // UUID
  title: string;
  author: string;
  genre: string[];
  status: 'available' | 'borrowed' | 'reserved';
  coverUrl: string; // placeholder if null
  summary: string; // max 500 chars
}

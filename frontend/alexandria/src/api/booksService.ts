import apiClient from './apiClient';
import type { Book } from '../types/Book';

/**
 * Response structure from the backend API
 */
interface BackendBook {
  id: number;
  title: string;
  author: string;
  isbn: string;
  summary: string;
  cover: string | null;
  total_copies: number;
  available_copies: number;
  current_status: string;
  created_at: string;
  updated_at: string;
}

/**
 * Maps backend book data (snake_case) to frontend Book interface (camelCase)
 */
const mapBackendBookToFrontend = (backendBook: BackendBook): Book => {
  // Determine status based on current_status
  let status: Book['status'] = 'available';
  if (backendBook.current_status === 'Reserved') {
    status = 'reserved';
  } else if (backendBook.current_status.includes('On Loan')) {
    status = 'borrowed';
  }

  // Get the full URL for the cover image
  // Backend returns the full URL if MEDIA_URL is configured
  const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
  const coverUrl = backendBook.cover 
    ? (backendBook.cover.startsWith('http') 
        ? backendBook.cover 
        : `${backendUrl}${backendBook.cover}`)
    : '/placeholder-book-cover.jpg';

  return {
    id: backendBook.id.toString(),
    title: backendBook.title,
    author: backendBook.author,
    genre: [], // Backend doesn't have genre field
    status,
    coverUrl,
    summary: backendBook.summary || '',
  };
};

/**
 * Fetches all books from the backend API
 * @returns Promise<Book[]> Array of books
 * @throws Error if the API request fails
 */
export const fetchBooks = async (): Promise<Book[]> => {
  try {
    console.log('Fetching books from:', apiClient.defaults.baseURL + '/books/');
    const response = await apiClient.get<BackendBook[]>('/books/');
    console.log('Books fetched successfully:', response.data.length, 'books');
    return response.data.map(mapBackendBookToFrontend);
  } catch (error: any) {
    console.error('Error fetching books:', error);
    console.error('Error details:', error.response?.status, error.response?.data, error.message);
    throw new Error(`Failed to fetch books: ${error.message}`);
  }
};

/**
 * Fetches a single book by ID
 * @param bookId - The ID of the book to fetch
 * @returns Promise<Book> The book details
 * @throws Error if the API request fails
 */
export const fetchBookById = async (bookId: string): Promise<Book> => {
  try {
    const response = await apiClient.get<BackendBook>(`/books/${bookId}/`);
    return mapBackendBookToFrontend(response.data);
  } catch (error) {
    console.error(`Error fetching book ${bookId}:`, error);
    throw new Error(`Failed to fetch book with ID ${bookId}`);
  }
};

/**
 * Creates a reservation for a book
 * @param bookId - The ID of the book to reserve
 * @param userInfo - Guest user contact information
 * @returns Promise<any> The reservation details
 * @throws Error if the API request fails
 */
export const createReservation = async (
  bookId: string,
  userInfo: {
    first_name: string;
    last_name: string;
    email: string;
    phone_number?: string;
    address?: string;
  }
): Promise<any> => {
  try {
    const response = await apiClient.post('/reservations/', {
      book_id: parseInt(bookId),
      ...userInfo
    });
    return response.data;
  } catch (error: any) {
    console.error(`Error creating reservation for book ${bookId}:`, error);
    const errorMessage = error.response?.data?.detail || error.response?.data?.error || error.message;
    throw new Error(errorMessage);
  }
};

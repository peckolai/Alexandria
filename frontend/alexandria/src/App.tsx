import { useEffect, useState } from '@lynx-js/react'

import './App.css'
import { Gallery } from './components/Gallery'
import { BookDetails } from './components/BookDetails'
import { SearchBar } from './components/SearchBar'
import { fetchBooks } from './api/booksService'
import type { Book } from './types/Book'

export function App(props: {
  onRender?: () => void
}) {
  const [books, setBooks] = useState<Book[]>([])
  const [filteredBooks, setFilteredBooks] = useState<Book[]>([])
  const [selectedBook, setSelectedBook] = useState<Book | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadBooks = async () => {
      try {
        setLoading(true)
        const data = await fetchBooks()
        setBooks(data)
        setFilteredBooks(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load books')
      } finally {
        setLoading(false)
      }
    }

    loadBooks()
  }, [])

  props.onRender?.()

  const handleSearch = (query: string) => {
    const filtered = books.filter(
      (book) =>
        book.title.toLowerCase().includes(query.toLowerCase()) ||
        book.author.toLowerCase().includes(query.toLowerCase())
    )
    setFilteredBooks(filtered)
  }

  const handleBookSelect = (book: Book) => {
    console.log('Book selected in App:', book.title)
    setSelectedBook(book)
  }

  const handleBackToList = () => {
    setSelectedBook(null)
  }

  return (
    <view>
      <view className='Background' />
      <view className='App'>
        {selectedBook ? (
          <BookDetails book={selectedBook} onBack={handleBackToList} />
        ) : (
          <>
            <view className='Banner'>
              <text className='Title'>Александрия</text>
              <text className='Subtitle'>Библиотечна система</text>
            </view>
            <view className='Content'>
              <SearchBar onSearch={handleSearch} />
              {loading && <text className='LoadingText'>Зареждане...</text>}
              {error && <text className='ErrorText'>{error}</text>}
              {!loading && !error && <Gallery bookData={filteredBooks} onBookSelect={handleBookSelect} />}
            </view>
          </>
        )}
      </view>
    </view>
  )
}

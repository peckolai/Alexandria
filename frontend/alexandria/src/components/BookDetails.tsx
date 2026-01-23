import { useState } from '@lynx-js/react';
import type { Book } from '../types/Book';
import { createReservation } from '../api/booksService';

interface BookDetailsProps {
  book: Book;
  onBack: () => void;
}

export const BookDetails = ({ book, onBack }: BookDetailsProps) => {
  const [showForm, setShowForm] = useState(false);
  const [reserving, setReserving] = useState(false);
  const [reservationMessage, setReservationMessage] = useState<string | null>(null);
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone_number: '',
    address: ''
  });
  
  const statusClass = {
    available: 'StatusAvailable',
    borrowed: 'StatusBorrowed',
    reserved: 'StatusReserved',
  };

  const statusText = {
    available: 'Налична',
    borrowed: 'Заета',
    reserved: 'Резервирана',
  };

  const handleShowForm = () => {
    setShowForm(true);
    setReservationMessage(null);
  };

  const handleInputChange = (field: string, value: string) => {
    console.log(`Input changed: ${field} = ${value}`);
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmitReservation = async () => {
    console.log('Form data:', formData);
    if (!formData.first_name || !formData.last_name || !formData.email) {
      setReservationMessage('Моля, попълнете задължителните полета');
      return;
    }

    setReserving(true);
    setReservationMessage(null);
    
    try {
      await createReservation(book.id, formData);
      setReservationMessage('Книгата е успешно резервирана!');
      setShowForm(false);
      console.log('Book reserved successfully:', book.title);
    } catch (error: any) {
      setReservationMessage(error.message || 'Грешка при резервация');
      console.error('Error reserving book:', error);
    } finally {
      setReserving(false);
    }
  };

  const handleCancelForm = () => {
    setShowForm(false);
    setFormData({
      first_name: '',
      last_name: '',
      email: '',
      phone_number: '',
      address: ''
    });
  };

  return (
    <view className="details-wrapper">
      <view className="details-header">
        <text className="details-title">Детайли за книгата</text>
      </view>
      
      <scroll-view className="details-content">
        <view className="details-card">
          {(book.coverUrl && book.coverUrl !== '/placeholder-book-cover.jpg') ? (
            <image src={book.coverUrl} className="details-cover" />
          ) : (
            <view className="details-cover-placeholder">
              <text className="details-placeholder-text">📚</text>
            </view>
          )}
          
          <view className="details-info">
            <text className="details-book-title">{book.title}</text>
            <text className="details-book-author">от {book.author}</text>
            
            <text className={`BookStatus ${statusClass[book.status]}`}>
              {statusText[book.status]}
            </text>
            
            {book.summary && (
              <view className="details-summary">
                <text className="details-label">Резюме:</text>
                <text className="details-description">{book.summary}</text>
              </view>
            )}

            {reservationMessage && (
              <view className={`reservation-message ${reservationMessage.includes('успешно') ? 'success' : 'error'}`}>
                <text className="reservation-message-text">{reservationMessage}</text>
              </view>
            )}

            {book.status === 'available' && !showForm && (
              <view className="reserve-button" bindtap={handleShowForm}>
                <text className="reserve-button-text">Запази</text>
              </view>
            )}

            {showForm && (
              <view className="reservation-form">
                <text className="form-title">Данни за резервация</text>
                
                <view className="form-field">
                  <text className="form-label">Име *</text>
                  <input 
                    className="form-input" 
                    bindinput={(e: any) => handleInputChange('first_name', e.detail.value)}
                    placeholder="Въведете име"
                  />
                </view>

                <view className="form-field">
                  <text className="form-label">Фамилия *</text>
                  <input 
                    className="form-input" 
                    bindinput={(e: any) => handleInputChange('last_name', e.detail.value)}
                    placeholder="Въведете фамилия"
                  />
                </view>

                <view className="form-field">
                  <text className="form-label">Email *</text>
                  <input 
                    className="form-input" 
                    bindinput={(e: any) => handleInputChange('email', e.detail.value)}
                    placeholder="Въведете email"
                  />
                </view>

                <view className="form-field">
                  <text className="form-label">Телефон</text>
                  <input 
                    className="form-input" 
                    bindinput={(e: any) => handleInputChange('phone_number', e.detail.value)}
                    placeholder="Въведете телефон"
                  />
                </view>

                <view className="form-field">
                  <text className="form-label">Адрес</text>
                  <input 
                    className="form-input" 
                    bindinput={(e: any) => handleInputChange('address', e.detail.value)}
                    placeholder="Въведете адрес"
                  />
                </view>

                <view className="form-buttons">
                  <view className="form-button cancel" bindtap={handleCancelForm}>
                    <text className="form-button-text">Отказ</text>
                  </view>
                  <view className="form-button submit" bindtap={handleSubmitReservation}>
                    <text className="form-button-text">
                      {reserving ? 'Резервиране...' : 'Потвърди'}
                    </text>
                  </view>
                </view>
              </view>
            )}

            <view className="back-to-list-button" bindtap={onBack}>
              <text className="back-to-list-text">← Обратно към списъка</text>
            </view>
          </view>
        </view>
      </scroll-view>
    </view>
  );
};

import { useState } from '@lynx-js/react';

interface SearchBarProps {
  onSearch: (query: string) => void;
  placeholder?: string;
}

export const SearchBar = ({ onSearch, placeholder = 'Търси по заглавие или автор...' }: SearchBarProps) => {
  const [query, setQuery] = useState('');

  const handleChange = (e: any) => {
    const value = e.detail.value;
    setQuery(value);
    onSearch(value);
  };

  return (
    <view className="SearchContainer">
      <input
        type="text"
        bindinput={handleChange}
        placeholder={placeholder}
        className="SearchInput"
      />
    </view>
  );
};

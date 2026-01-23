import type { Book } from "../types/Book";
import "../index.css";
import {BookCard} from "../components/BookCard";

export const Gallery = (props: { bookData: Book[], onBookSelect: (book: Book) => void }) => {
    const {bookData, onBookSelect} = props;

    return (
        <view className="gallery-wrapper">
            <list
                className="list"
                list-type="waterfall"
                column-count={2}
                scroll-orientation="vertical"
                custom-list-name="list-container"
            >
                {bookData.map((book: Book, index: number) => {
                    const handleItemTap = () => {
                        onBookSelect(book);
                    };
                    
                    return (
                        <list-item
                            estimated-main-axis-size-px={150}
                            item-key={index.toString()}
                            key={index.toString()}
                            bindtap={handleItemTap}
                        >
                            <BookCard book={book} />
                        </list-item>
                    );
                })}
            </list>
        </view>
    );
};

export default Gallery;


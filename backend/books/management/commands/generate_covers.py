from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from books.models import Book
from PIL import Image, ImageDraw, ImageFont
import io
import random


class Command(BaseCommand):
    help = 'Generates book covers for all books without covers'

    def handle(self, *args, **kwargs):
        books = Book.objects.all()
        
        # Color schemes for different genres
        color_schemes = [
            ('#2C3E50', '#ECF0F1', '#E74C3C'),  # Dark blue, light, red accent
            ('#34495E', '#F39C12', '#ECF0F1'),  # Dark gray, orange, light
            ('#16A085', '#ECF0F1', '#E67E22'),  # Teal, light, orange
            ('#8E44AD', '#ECF0F1', '#F39C12'),  # Purple, light, gold
            ('#2980B9', '#ECF0F1', '#E74C3C'),  # Blue, light, red
            ('#C0392B', '#ECF0F1', '#F39C12'),  # Dark red, light, gold
            ('#27AE60', '#ECF0F1', '#E67E22'),  # Green, light, orange
            ('#D35400', '#ECF0F1', '#2C3E50'),  # Dark orange, light, dark blue
            ('#8B4513', '#F5DEB3', '#2F4F4F'),  # Brown, wheat, dark slate
            ('#1C2833', '#D4AF37', '#ECF0F1'),  # Very dark blue, gold, light
        ]
        
        updated_count = 0
        skipped_count = 0
        
        for book in books:
            if book.cover:
                skipped_count += 1
                self.stdout.write(
                    self.style.WARNING(f'- Skipped: {book.title} (already has cover)')
                )
                continue
            
            # Create image
            width, height = 400, 600
            color_scheme = random.choice(color_schemes)
            bg_color = color_scheme[0]
            text_color = color_scheme[1]
            accent_color = color_scheme[2]
            
            img = Image.new('RGB', (width, height), bg_color)
            draw = ImageDraw.Draw(img)
            
            # Draw decorative elements
            # Top border
            draw.rectangle([0, 0, width, 40], fill=accent_color)
            # Bottom border
            draw.rectangle([0, height-40, width, height], fill=accent_color)
            
            # Side decorations
            for i in range(10, height-10, 30):
                draw.ellipse([10, i, 30, i+20], fill=accent_color, outline=text_color)
                draw.ellipse([width-30, i, width-10, i+20], fill=accent_color, outline=text_color)
            
            # Try to load a font, fall back to default if not available
            try:
                # Try common font paths for Cyrillic support
                title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
                author_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
            except:
                try:
                    title_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 32)
                    author_font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 24)
                except:
                    title_font = ImageFont.load_default()
                    author_font = ImageFont.load_default()
            
            # Draw title (wrapped)
            title = book.title
            max_width = width - 80
            
            # Simple word wrapping
            words = title.split()
            lines = []
            current_line = []
            
            for word in words:
                test_line = ' '.join(current_line + [word])
                bbox = draw.textbbox((0, 0), test_line, font=title_font)
                if bbox[2] - bbox[0] <= max_width:
                    current_line.append(word)
                else:
                    if current_line:
                        lines.append(' '.join(current_line))
                    current_line = [word]
            
            if current_line:
                lines.append(' '.join(current_line))
            
            # Draw title lines
            y_position = 120
            for line in lines[:3]:  # Max 3 lines
                bbox = draw.textbbox((0, 0), line, font=title_font)
                text_width = bbox[2] - bbox[0]
                x = (width - text_width) // 2
                
                # Shadow effect
                draw.text((x+2, y_position+2), line, font=title_font, fill=bg_color)
                draw.text((x, y_position), line, font=title_font, fill=text_color)
                y_position += 45
            
            # Draw author
            author = book.author
            bbox = draw.textbbox((0, 0), author, font=author_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y_author = height - 120
            
            # Shadow effect
            draw.text((x+2, y_author+2), author, font=author_font, fill=bg_color)
            draw.text((x, y_author), author, font=author_font, fill=text_color)
            
            # Draw a book icon (simple)
            icon_x, icon_y = width//2 - 30, height//2 + 50
            draw.rectangle([icon_x, icon_y, icon_x+60, icon_y+70], fill=text_color, outline=accent_color, width=3)
            draw.line([icon_x+30, icon_y, icon_x+30, icon_y+70], fill=accent_color, width=2)
            
            # Save to BytesIO
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=95)
            buffer.seek(0)
            
            # Save to model
            filename = f"{book.isbn}.jpg"
            book.cover.save(filename, ContentFile(buffer.read()), save=True)
            
            updated_count += 1
            self.stdout.write(
                self.style.SUCCESS(f'✓ Generated cover for: {book.title}')
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n\nCover generation complete! Created {updated_count} covers, skipped {skipped_count}.'
            )
        )

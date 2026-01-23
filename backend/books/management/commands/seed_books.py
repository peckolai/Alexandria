from django.core.management.base import BaseCommand
from books.models import Book


class Command(BaseCommand):
    help = 'Seeds the database with sample books'

    def handle(self, *args, **kwargs):
        books_data = [
            {
                'title': 'Под игото',
                'author': 'Иван Вазов',
                'isbn': '9789544090456',
                'summary': 'Епичен роман за Априлското въстание и борбата на българския народ за свобода.',
                'total_copies': 5
            },
            {
                'title': 'Тютюн',
                'author': 'Димитър Димов',
                'isbn': '9789542607489',
                'summary': 'Социален роман за живота в България между двете световни войни.',
                'total_copies': 3
            },
            {
                'title': 'Железният светилник',
                'author': 'Димитър Талев',
                'isbn': '9789544091842',
                'summary': 'Първа част от тетралогията "Илинденски епопеи", разказваща за македонското освободително движение.',
                'total_copies': 4
            },
            {
                'title': 'Хайдушки копнения',
                'author': 'Христо Ботев',
                'isbn': '9789545001234',
                'summary': 'Сборник с революционни стихотворения на легендарния български поет и революционер.',
                'total_copies': 6
            },
            {
                'title': 'Немили-недраги',
                'author': 'Емилиян Станев',
                'isbn': '9789544091156',
                'summary': 'Исторически роман за живота на българските бежанци след Балканските войни.',
                'total_copies': 3
            },
            {
                'title': 'Крадецът на праскови',
                'author': 'Емилиян Станев',
                'isbn': '9789542606789',
                'summary': 'Приключенски роман за Мануш Войвода и неговата банда.',
                'total_copies': 7
            },
            {
                'title': 'Бай Ганьо',
                'author': 'Алеко Константинов',
                'isbn': '9789545001567',
                'summary': 'Сатирични разкази за типичния български търговец от края на 19 век.',
                'total_copies': 8
            },
            {
                'title': 'Записки по българските въстания',
                'author': 'Захарий Стоянов',
                'isbn': '9789544092345',
                'summary': 'Исторически мемоари за Априлското въстание от 1876 година.',
                'total_copies': 5
            },
            {
                'title': 'Песента на колелетата',
                'author': 'Богомил Райнов',
                'isbn': '9789542607123',
                'summary': 'Шпионски трилър за агент Емил Боев.',
                'total_copies': 4
            },
            {
                'title': 'Хъшове',
                'author': 'Георги Караславов',
                'isbn': '9789544090789',
                'summary': 'Роман за социалните промени в едно българско село.',
                'total_copies': 6
            },
            {
                'title': 'Градът на слепците',
                'author': 'Фани Попова-Мутафова',
                'isbn': '9789545001890',
                'summary': 'Исторически роман за българското средновековие и цар Иван Асен II.',
                'total_copies': 3
            },
            {
                'title': 'Пъдарят на светлината',
                'author': 'Николай Хайтов',
                'isbn': '9789542606456',
                'summary': 'Сборник с разкази от живота на родопските хора.',
                'total_copies': 4
            },
            {
                'title': 'Слънчеви песни',
                'author': 'Пенчо Славейков',
                'isbn': '9789544091456',
                'summary': 'Поетичен сборник с лирични стихотворения.',
                'total_copies': 3
            },
            {
                'title': 'Осъдени души',
                'author': 'Димитър Талев',
                'isbn': '9789545002345',
                'summary': 'Трета част от Илинденската епопея за трагичната съдба на македонските българи.',
                'total_copies': 5
            },
            {
                'title': 'Есенна меланхолия',
                'author': 'Йордан Йовков',
                'isbn': '9789542607890',
                'summary': 'Сборник с разкази за живота в българското село.',
                'total_copies': 4
            },
        ]

        created_count = 0
        skipped_count = 0

        for book_data in books_data:
            book, created = Book.objects.get_or_create(
                isbn=book_data['isbn'],
                defaults={
                    'title': book_data['title'],
                    'author': book_data['author'],
                    'summary': book_data['summary'],
                    'total_copies': book_data['total_copies']
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {book.title} by {book.author}')
                )
            else:
                skipped_count += 1
                self.stdout.write(
                    self.style.WARNING(f'- Skipped: {book.title} (already exists)')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n\nSeeding complete! Created {created_count} books, skipped {skipped_count}.'
            )
        )

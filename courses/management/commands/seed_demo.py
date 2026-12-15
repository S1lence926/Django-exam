from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from courses.models import Category, Course, Enrollment, Lesson


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми пользователями, курсами и записями'

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(username='examadmin', defaults={'email': 'admin@studyhub.ru', 'is_staff': True, 'is_superuser': True})
        admin.set_password('exam123')
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()

        student1, _ = User.objects.get_or_create(username='student1', defaults={'email': 'student1@studyhub.ru'})
        student1.set_password('exam123')
        student1.save()
        student2, _ = User.objects.get_or_create(username='student2', defaults={'email': 'student2@studyhub.ru'})
        student2.set_password('exam123')
        student2.save()

        programming, _ = Category.objects.get_or_create(name='Программирование', defaults={'description': 'Веб-разработка и алгоритмы'})
        design, _ = Category.objects.get_or_create(name='Дизайн', defaults={'description': 'UI/UX и графический дизайн'})
        business, _ = Category.objects.get_or_create(name='Бизнес', defaults={'description': 'Управление и маркетинг'})

        course_data = [
            ('Python для начинающих', 'Основы языка Python, переменные, условия и функции.', 'beginner', programming),
            ('Django с нуля', 'Создание веб-приложений с моделями, формами и авторизацией.', 'intermediate', programming),
            ('Основы UI-дизайна', 'Типографика, композиция, сетки и прототипирование интерфейсов.', 'beginner', design),
            ('Продвинутый Figma', 'Компоненты, автолэйауты и разработка дизайн-системы.', 'advanced', design),
            ('Цифровой маркетинг', 'Контент, реклама и анализ эффективности продвижения.', 'intermediate', business),
        ]

        courses = []
        for index, (title, description, level, category) in enumerate(course_data):
            course, _ = Course.objects.update_or_create(
                title=title,
                defaults={
                    'description': description,
                    'level': level,
                    'category': category,
                    'author': admin if index % 2 == 0 else student1,
                    'is_published': True,
                },
            )
            courses.append(course)

        lesson_names = [
            ('Введение', 'Познакомимся с темой курса и поставим учебные цели.', 1),
            ('Основные понятия', 'Разберём ключевые понятия и посмотрим примеры.', 2),
            ('Практическая работа', 'Закрепим материал в небольшой практической задаче.', 3),
        ]
        for course in courses:
            for title, content, order in lesson_names:
                Lesson.objects.update_or_create(
                    course=course,
                    order=order,
                    defaults={'title': title, 'content': content},
                )

        Enrollment.objects.update_or_create(user=student1, course=courses[0], defaults={'status': 'active', 'progress': 35})
        Enrollment.objects.update_or_create(user=student1, course=courses[1], defaults={'status': 'completed', 'progress': 100})
        Enrollment.objects.update_or_create(user=student1, course=courses[2], defaults={'status': 'paused', 'progress': 15})
        Enrollment.objects.update_or_create(user=student2, course=courses[0], defaults={'status': 'active', 'progress': 65})
        Enrollment.objects.update_or_create(user=student2, course=courses[3], defaults={'status': 'active', 'progress': 25})
        Enrollment.objects.update_or_create(user=student2, course=courses[4], defaults={'status': 'completed', 'progress': 100})

        self.stdout.write(self.style.SUCCESS('Демо-база успешно заполнена'))

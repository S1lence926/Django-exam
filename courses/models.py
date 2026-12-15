from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField('Название', max_length=100)
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Course(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Начальный'),
        ('intermediate', 'Средний'),
        ('advanced', 'Продвинутый'),
    ]

    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    level = models.CharField('Уровень', max_length=20, choices=LEVEL_CHOICES, default='beginner')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='courses', verbose_name='Категория')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='authored_courses', verbose_name='Автор')
    is_published = models.BooleanField('Опубликован', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('course_detail', args=[self.pk])


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons', verbose_name='Курс')
    title = models.CharField('Тема урока', max_length=200)
    content = models.TextField('Материал')
    order = models.PositiveIntegerField('Порядок', default=1)

    class Meta:
        verbose_name = 'Урок'
        verbose_name_plural = 'Уроки'
        ordering = ['order']
        unique_together = ('course', 'order')

    def __str__(self):
        return f'{self.course.title}: {self.title}'


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активная'),
        ('completed', 'Завершена'),
        ('paused', 'На паузе'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments', verbose_name='Пользователь')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments', verbose_name='Курс')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='active')
    progress = models.PositiveSmallIntegerField('Прогресс, %', default=0)
    enrolled_at = models.DateTimeField('Дата записи', auto_now_add=True)

    class Meta:
        verbose_name = 'Запись на курс'
        verbose_name_plural = 'Записи на курсы'
        unique_together = ('user', 'course')

    def __str__(self):
        return f'{self.user.username} — {self.course.title}'

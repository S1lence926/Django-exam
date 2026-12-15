from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Course, Enrollment


class CourseApplicationTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('owner', password='password123')
        self.student = User.objects.create_user('student', password='password123')
        self.category = Category.objects.create(name='Тестовая категория')
        self.course = Course.objects.create(
            title='Тестовый курс',
            description='Описание тестового курса',
            level='beginner',
            category=self.category,
            author=self.owner,
        )

    def test_duplicate_enrollment_is_not_created(self):
        self.client.login(username='student', password='password123')
        url = reverse('enroll', args=[self.course.pk])
        self.client.get(url)
        self.client.get(url)
        self.assertEqual(Enrollment.objects.filter(user=self.student, course=self.course).count(), 1)

    def test_another_user_cannot_edit_course(self):
        self.client.login(username='student', password='password123')
        response = self.client.get(reverse('course_edit', args=[self.course.pk]))
        self.assertEqual(response.status_code, 403)

    def test_search_works_with_category_filter(self):
        response = self.client.get(reverse('course_list'), {'q': 'тест', 'category': self.category.pk})
        self.assertContains(response, 'Тестовый курс')

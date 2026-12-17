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
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(Enrollment.objects.filter(user=self.student, course=self.course).count(), 1)

    def test_another_user_cannot_edit_course(self):
        self.client.login(username='student', password='password123')
        response = self.client.get(reverse('course_edit', args=[self.course.pk]))
        self.assertEqual(response.status_code, 403)

    def test_search_works_with_category_filter(self):
        response = self.client.get(reverse('course_list'), {'q': 'тест', 'category': self.category.pk})
        self.assertContains(response, 'Тестовый курс')

    def test_get_enroll_does_not_create_enrollment(self):
        self.client.login(username='student', password='password123')
        response = self.client.get(reverse('enroll', args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Enrollment.objects.filter(user=self.student, course=self.course).exists())

    def test_post_enroll_creates_one_enrollment(self):
        self.client.login(username='student', password='password123')
        url = reverse('enroll', args=[self.course.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(Enrollment.objects.filter(user=self.student, course=self.course).count(), 1)

    def test_student_cannot_open_statistics(self):
        self.client.login(username='student', password='password123')
        response = self.client.get(reverse('statistics'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_owner_can_open_statistics(self):
        self.client.login(username='owner', password='password123')
        response = self.client.get(reverse('statistics'))
        self.assertEqual(response.status_code, 200)

    def test_progress_100_sets_completed_status(self):
        self.client.login(username='student', password='password123')
        enrollment = Enrollment.objects.create(user=self.student, course=self.course)
        response = self.client.post(reverse('enrollment_edit', args=[enrollment.pk]), {
            'status': 'active',
            'progress': 100,
        })
        enrollment.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(enrollment.status, 'completed')
        self.assertEqual(enrollment.progress, 100)

    def test_progress_cannot_exceed_100(self):
        self.client.login(username='student', password='password123')
        enrollment = Enrollment.objects.create(user=self.student, course=self.course)
        response = self.client.post(reverse('enrollment_edit', args=[enrollment.pk]), {
            'status': 'active',
            'progress': 101,
        })
        enrollment.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Прогресс не может быть больше 100%')
        self.assertEqual(enrollment.progress, 0)

    def test_admin_account_exists_and_can_login(self):
        self.assertTrue(User.objects.filter(username='admin', is_staff=True, is_superuser=True).exists())
        self.assertTrue(self.client.login(username='admin', password='admin123'))

    def test_student_cannot_open_admin_panel(self):
        self.client.login(username='student', password='password123')
        response = self.client.get(reverse('admin_panel'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

    def test_staff_can_open_admin_panel(self):
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('admin_panel'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Админ-панель')
        self.assertContains(response, 'Тестовый курс')

    def test_student_cannot_create_course(self):
        self.client.login(username='student', password='password123')
        response = self.client.get(reverse('course_create'))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_create_course(self):
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('course_create'))
        self.assertEqual(response.status_code, 200)

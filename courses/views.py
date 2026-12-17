from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Max, Min, Q
from django.db.models.functions import Lower
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from .forms import CourseForm, EnrollmentForm, LessonForm, SignUpForm
from .models import Category, Course, Enrollment, Lesson


def home(request):
    courses = Course.objects.filter(is_published=True).select_related('category', 'author')[:6]
    return render(request, 'courses/home.html', {'courses': courses})


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.email = form.cleaned_data['email']
            user.save()
            login(request, user)
            messages.success(request, 'Регистрация завершена.')
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


def course_list(request):
    courses = Course.objects.filter(is_published=True).select_related('category', 'author').annotate(
        lesson_count=Count('lessons'),
        enrollment_count=Count('enrollments'),
    )
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    level = request.GET.get('level', '')
    sort = request.GET.get('sort', '-created_at')

    if query:
        course_query = Q(title__icontains=query)
        course_query |= Q(title__icontains=query.capitalize())
        course_query |= Q(title__icontains=query.upper())
        course_query |= Q(title__icontains=query.lower())
        courses = courses.filter(course_query)
    if category_id:
        courses = courses.filter(category_id=category_id)
    if level:
        courses = courses.filter(level=level)

    allowed_sorting = {'title': 'title', '-title': '-title', '-created_at': '-created_at', 'created_at': 'created_at'}
    courses = courses.order_by(Lower('title') if sort == 'title' else allowed_sorting.get(sort, '-created_at'))

    paginator = Paginator(courses, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'courses/course_list.html', {
        'courses': page_obj.object_list,
        'page_obj': page_obj,
        'categories': Category.objects.all(),
        'levels': Course.LEVEL_CHOICES,
    })


class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['lessons'] = self.object.lessons.all()
        context['enrollment'] = None
        if self.request.user.is_authenticated:
            context['enrollment'] = Enrollment.objects.filter(
                user=self.request.user, course=self.object
            ).first()
        return context


class CourseCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Course
    form_class = CourseForm
    template_name = 'courses/course_form.html'

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Курс создан.')
        return super().form_valid(form)


class CourseAuthorMixin(UserPassesTestMixin):
    def test_func(self):
        course = self.get_object()
        return self.request.user == course.author or self.request.user.is_superuser


class CourseUpdateView(CourseAuthorMixin, UpdateView):
    model = Course
    form_class = CourseForm
    template_name = 'courses/course_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Курс обновлён.')
        return super().form_valid(form)


class CourseDeleteView(CourseAuthorMixin, DeleteView):
    model = Course
    template_name = 'courses/course_confirm_delete.html'

    def form_valid(self, form):
        messages.success(self.request, 'Курс удалён.')
        return super().form_valid(form)

    def get_success_url(self):
        return '/courses/'


@login_required
def lesson_create(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.user != course.author and not request.user.is_superuser:
        messages.error(request, 'Редактировать уроки этого курса может только автор.')
        return redirect('course_detail', pk=course.pk)

    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            messages.success(request, 'Урок добавлен.')
            return redirect('course_detail', pk=course.pk)
    else:
        form = LessonForm()
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})


@login_required
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk, is_published=True)
    if request.method != 'POST':
        return redirect('course_detail', pk=course.pk)

    enrollment, created = Enrollment.objects.get_or_create(user=request.user, course=course)
    if created:
        messages.success(request, 'Вы записались на курс.')
    else:
        messages.info(request, 'Вы уже записаны на этот курс.')
    return redirect('dashboard')


@login_required
def dashboard(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related('course', 'course__category')
    authored = Course.objects.filter(author=request.user).annotate(
        lesson_count=Count('lessons'),
        enrollment_count=Count('enrollments'),
    )
    return render(request, 'courses/dashboard.html', {
        'enrollments': enrollments,
        'authored': authored,
    })


@login_required
def enrollment_update(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk, user=request.user)
    if request.method == 'POST':
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Прогресс обновлён.')
            return redirect('dashboard')
    else:
        form = EnrollmentForm(instance=enrollment)
    return render(request, 'courses/enrollment_form.html', {'form': form, 'enrollment': enrollment})


@staff_member_required
def admin_panel(request):
    counts = {
        'users': User.objects.count(),
        'courses': Course.objects.count(),
        'lessons': Lesson.objects.count(),
        'enrollments': Enrollment.objects.count(),
        'published': Course.objects.filter(is_published=True).count(),
    }
    average_progress = Enrollment.objects.aggregate(value=Avg('progress'))['value'] or 0
    recent_enrollments = Enrollment.objects.select_related('user', 'course').order_by('-enrolled_at')[:8]
    recent_courses = Course.objects.select_related('author', 'category').order_by('-created_at')[:8]
    return render(request, 'courses/admin_panel.html', {
        'counts': counts,
        'average_progress': round(average_progress),
        'recent_enrollments': recent_enrollments,
        'recent_courses': recent_courses,
    })


@login_required
def statistics(request):
    if not request.user.is_superuser:
        has_authored_course = Course.objects.filter(author=request.user).exists()
        if not has_authored_course:
            messages.error(request, 'Статистика доступна только авторам курсов и администратору.')
            return redirect('dashboard')

    course_totals = Course.objects.aggregate(
        total=Count('id'),
        average_progress=Avg('enrollments__progress'),
    )
    enrollment_totals = Enrollment.objects.aggregate(
        total=Count('id'),
        average_progress=Avg('progress'),
        min_progress=Min('progress'),
        max_progress=Max('progress'),
    )
    category_stats = Category.objects.annotate(
        course_count=Count('courses'),
        enrollment_count=Count('courses__enrollments'),
        average_progress=Avg('courses__enrollments__progress'),
    )
    course_stats = Course.objects.annotate(
        lesson_count=Count('lessons'),
        student_count=Count('enrollments'),
    )
    return render(request, 'courses/statistics.html', {
        'course_totals': course_totals,
        'enrollment_totals': enrollment_totals,
        'category_stats': category_stats,
        'course_stats': course_stats,
    })

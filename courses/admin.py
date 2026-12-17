from django.contrib import admin
from .models import Category, Course, Lesson, Enrollment

admin.site.site_header = 'StudyHub Administration'
admin.site.site_title = 'StudyHub Admin'
admin.site.index_title = 'Управление учебной платформой'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)
    list_per_page = 20


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'level', 'is_published', 'created_at')
    list_filter = ('level', 'category', 'is_published')
    search_fields = ('title', 'description')
    list_select_related = ('category', 'author')
    date_hierarchy = 'created_at'
    inlines = [LessonInline]
    list_per_page = 20


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title', 'content')
    list_select_related = ('course',)
    list_per_page = 30


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'status', 'progress', 'enrolled_at')
    list_filter = ('status', 'course')
    search_fields = ('user__username', 'course__title')
    list_select_related = ('user', 'course')
    list_per_page = 30
    date_hierarchy = 'enrolled_at'

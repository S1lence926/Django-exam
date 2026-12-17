from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Course, Lesson, Enrollment


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label='E-mail')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ('title', 'description', 'level', 'category', 'is_published')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'level': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
        }


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ('title', 'content', 'order')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ('status', 'progress')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'progress': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
        }

    def clean_progress(self):
        progress = self.cleaned_data['progress']
        if progress < 0:
            raise forms.ValidationError('Прогресс не может быть отрицательным.')
        if progress > 100:
            raise forms.ValidationError('Прогресс не может быть больше 100%.')
        return progress

    def save(self, commit=True):
        enrollment = super().save(commit=False)
        if enrollment.progress == 100:
            enrollment.status = 'completed'
        elif enrollment.status == 'completed' and enrollment.progress < 100:
            enrollment.status = 'active'
        if commit:
            enrollment.save()
        return enrollment

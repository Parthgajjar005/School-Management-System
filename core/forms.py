from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Assignment, Submission


class SimpleUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email", "role")


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ("title", "description", "type", "subject", "due_date", "file", "image")


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ("submitted_file", "submitted_image")




from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_ADMIN = 'admin'
    ROLE_TEACHER = 'teacher'
    ROLE_STUDENT = 'student'
    ROLE_PARENT = 'parent'
    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Admin'),
        (ROLE_TEACHER, 'Teacher'),
        (ROLE_STUDENT, 'Student'),
        (ROLE_PARENT, 'Parent'),
    ]
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default=ROLE_STUDENT)


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    subjects = models.ManyToManyField(Subject, blank=True)

    def __str__(self):
        return f"Teacher: {self.user.get_full_name() or self.user.username}"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField(max_length=50, unique=True)
    class_name = models.CharField(max_length=50)
    section = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return f"{self.roll_number} - {self.user.get_full_name() or self.user.username}"


class ParentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='parent_profile')
    child = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='parents')

    def __str__(self):
        return f"Parent: {self.user.get_full_name() or self.user.username} -> {self.child}"


class Assignment(models.Model):
    TYPE_ASSIGNMENT = 'assignment'
    TYPE_NOTE = 'note'
    TYPE_CHOICES = [
        (TYPE_ASSIGNMENT, 'Assignment'),
        (TYPE_NOTE, 'Note'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_assignments')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_ASSIGNMENT)
    file = models.FileField(upload_to='assignments/', blank=True, null=True)
    image = models.ImageField(upload_to='assignments/images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} ({self.get_type_display()})"


class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions')
    submitted_file = models.FileField(upload_to='submissions/', blank=True, null=True)
    submitted_image = models.ImageField(upload_to='submissions/images/', blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)

    class Meta:
        unique_together = ('assignment', 'student')


class Complaint(models.Model):
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints_made')
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='complaints_received')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class DoubtThread(models.Model):
    subject = models.CharField(max_length=200)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doubt_threads')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject


class DoubtMessage(models.Model):
    thread = models.ForeignKey(DoubtThread, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(blank=True)
    attachment = models.FileField(upload_to='doubts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.

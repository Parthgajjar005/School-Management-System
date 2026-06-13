from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Subject, TeacherProfile, StudentProfile, ParentProfile, Assignment, Submission, Complaint, DoubtThread, DoubtMessage


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role', {'fields': ('role',)}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = BaseUserAdmin.list_filter + ('role',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('user',)
    filter_horizontal = ('subjects',)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_number', 'class_name', 'section')
    search_fields = ('roll_number', 'user__username', 'user__first_name', 'user__last_name')


@admin.register(ParentProfile)
class ParentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'child')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'type', 'subject', 'created_by', 'due_date', 'created_at')
    list_filter = ('type', 'subject', 'due_date')
    search_fields = ('title', 'description')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'submitted_at', 'is_approved')
    list_filter = ('is_approved',)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'student', 'created_at')


class DoubtMessageInline(admin.TabularInline):
    model = DoubtMessage
    extra = 0


@admin.register(DoubtThread)
class DoubtThreadAdmin(admin.ModelAdmin):
    list_display = ('subject', 'student', 'created_at')
    inlines = [DoubtMessageInline]

# Register your models here.

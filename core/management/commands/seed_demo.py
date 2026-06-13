from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import User, Subject, TeacherProfile, StudentProfile, ParentProfile, Assignment


class Command(BaseCommand):
    help = 'Seed demo data: subjects, users (teacher/student/parent), assignments'

    def handle(self, *args, **options):
        # Subjects
        math,_ = Subject.objects.get_or_create(name='Math')
        sci,_ = Subject.objects.get_or_create(name='Science')

        # Users
        teacher,_ = User.objects.get_or_create(username='teacher1', defaults={'role': 'teacher', 'email': 'teacher1@example.com'})
        if not teacher.has_usable_password():
            teacher.set_password('Pass@12345'); teacher.save()
        TeacherProfile.objects.get_or_create(user=teacher)
        teacher.teacher_profile.subjects.set([math, sci])

        student,_ = User.objects.get_or_create(username='student1', defaults={'role': 'student', 'email': 'student1@example.com'})
        if not student.has_usable_password():
            student.set_password('Pass@12345'); student.save()
        sp,_ = StudentProfile.objects.get_or_create(user=student, defaults={'roll_number':'R001','class_name':'10','section':'A'})

        parent,_ = User.objects.get_or_create(username='parent1', defaults={'role': 'parent', 'email': 'parent1@example.com'})
        if not parent.has_usable_password():
            parent.set_password('Pass@12345'); parent.save()
        ParentProfile.objects.get_or_create(user=parent, child=sp)

        # Assignments
        Assignment.objects.get_or_create(title='Algebra Homework', defaults={
            'description':'Solve exercises 1-10', 'created_by': teacher, 'subject': math,
            'due_date': timezone.now().date() + timezone.timedelta(days=2), 'type':'assignment'
        })
        Assignment.objects.get_or_create(title='Science Notes: Photosynthesis', defaults={
            'description':'Read the attached notes', 'created_by': teacher, 'subject': sci,
            'type':'note'
        })

        self.stdout.write(self.style.SUCCESS('Demo data seeded.'))



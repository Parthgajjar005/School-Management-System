from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.utils import timezone
from django.contrib.auth import get_user_model
from core.models import Assignment, Submission


class Command(BaseCommand):
    help = 'Send deadline reminders (console email backend)'

    def handle(self, *args, **options):
        today = timezone.now().date()
        soon = today + timezone.timedelta(days=2)
        assignments = Assignment.objects.filter(due_date__isnull=False, due_date__lte=soon)

        User = get_user_model()
        students = User.objects.filter(role='student')
        for a in assignments:
            for s in students:
                # Skip if already submitted
                if Submission.objects.filter(assignment=a, student=s).exists():
                    continue
                subject = f"Reminder: {a.title} due {a.due_date}"
                body = (
                    f"Hello {s.username},\n\n"
                    f"Assignment '{a.title}' is due on {a.due_date}.\n"
                    f"Please submit via the portal.\n\n"
                    f"- School Manager"
                )
                send_mail(subject, body, 'no-reply@school.local', [s.email or 'student@example.com'])
                self.stdout.write(self.style.SUCCESS(f"Reminder queued for {s.username} - {a.title}"))



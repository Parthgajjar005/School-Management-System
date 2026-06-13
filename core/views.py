from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q
from django.utils import timezone
from .models import User, Assignment, Submission, Subject, StudentProfile, DoubtThread, DoubtMessage


def get_current_role(request):
    # Demo role from session; default to student
    return request.session.get('demo_role') or (getattr(request.user, 'role', None) or 'student')


def get_demo_user(role: str):
    user = User.objects.filter(role=role).first()
    return user


def home(request):
    return render(request, 'home.html')


def login_view(request):
    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        password = request.POST.get('password') or ''
        user = authenticate(request, username=username, password=password)
        if not user:
            # Try login via email
            try:
                u = User.objects.get(email__iexact=username)
                user = authenticate(request, username=u.username, password=password)
            except User.DoesNotExist:
                user = None
        if user:
            login(request, user)
            return redirect('dashboard')
        return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')


def logout_view(request):
    # For demo, also clear role
    try:
        logout(request)
    except Exception:
        pass
    request.session.pop('demo_role', None)
    return redirect('home')


def dashboard(request):
    role = get_current_role(request)
    context = {'role': role, 'today': timezone.now().date()}
    if role == User.ROLE_TEACHER:
        demo_teacher = get_demo_user(User.ROLE_TEACHER)
        context['assignments'] = Assignment.objects.filter(created_by=demo_teacher).order_by('-created_at')[:10]
    elif role == User.ROLE_STUDENT:
        context['assignments'] = Assignment.objects.order_by('-created_at')[:10]
    elif role == User.ROLE_PARENT:
        parent_user = get_demo_user(User.ROLE_PARENT)
        child = getattr(parent_user.parent_profile, 'child', None) if parent_user and hasattr(parent_user, 'parent_profile') else None
        context['child'] = child
        if child:
            context['assignments'] = Assignment.objects.order_by('-created_at')[:10]
    else:
        # Admin overview
        context['counts'] = {
            'teachers': User.objects.filter(role=User.ROLE_TEACHER).count(),
            'students': User.objects.filter(role=User.ROLE_STUDENT).count(),
            'parents': User.objects.filter(role=User.ROLE_PARENT).count(),
            'assignments': Assignment.objects.count(),
        }
    return render(request, 'dashboard.html', context)


def assignment_create(request):
    role = get_current_role(request)
    if role not in [User.ROLE_TEACHER, User.ROLE_ADMIN]:
        return HttpResponseForbidden()
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        type_val = request.POST.get('type')
        subject_id = request.POST.get('subject')
        due_date = request.POST.get('due_date')
        file = request.FILES.get('file')
        image = request.FILES.get('image')

        subject = Subject.objects.filter(id=subject_id).first() if subject_id else None
        created_by = get_demo_user(User.ROLE_TEACHER) if role == User.ROLE_TEACHER else get_demo_user(User.ROLE_ADMIN)
        assignment = Assignment.objects.create(
            title=title,
            description=description,
            type=type_val,
            subject=subject,
            created_by=created_by,
            due_date=due_date or None,
            file=file,
            image=image,
        )
        return redirect('assignment_detail', assignment_id=assignment.id)
    return render(request, 'assignment_create.html', {
        'subjects': Subject.objects.all(),
    })


def assignment_list(request):
    qs = Assignment.objects.all().order_by('-created_at')
    subject = request.GET.get('subject')
    teacher = request.GET.get('teacher')
    status_filter = request.GET.get('status')  # due_today, pending, completed
    keyword = request.GET.get('q')

    if subject:
        qs = qs.filter(subject__name__icontains=subject)
    if teacher:
        qs = qs.filter(created_by__username__icontains=teacher)
    if keyword:
        qs = qs.filter(Q(title__icontains=keyword) | Q(description__icontains=keyword))

    if status_filter:
        today = timezone.now().date()
        if status_filter == 'due_today':
            qs = qs.filter(due_date=today)
        elif status_filter == 'pending':
            qs = qs.filter(Q(due_date__gte=today) | Q(due_date__isnull=True))
        elif status_filter == 'completed' and get_current_role(request) == User.ROLE_STUDENT:
            demo_student = get_demo_user(User.ROLE_STUDENT)
            submitted_ids = Submission.objects.filter(student=demo_student).values_list('assignment_id', flat=True)
            qs = qs.filter(id__in=submitted_ids)

    return render(request, 'assignment_list.html', {'assignments': qs, 'subjects': Subject.objects.all(), 'now': timezone.now()})


def assignment_detail(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    submission = None
    if get_current_role(request) == User.ROLE_STUDENT:
        demo_student = get_demo_user(User.ROLE_STUDENT)
        if demo_student:
            submission = Submission.objects.filter(assignment=assignment, student=demo_student).first()
    return render(request, 'assignment_detail.html', {'assignment': assignment, 'submission': submission})


def assignment_submit(request, assignment_id):
    if get_current_role(request) != User.ROLE_STUDENT:
        return HttpResponseForbidden()
    assignment = get_object_or_404(Assignment, id=assignment_id)
    if request.method == 'POST':
        submitted_file = request.FILES.get('submitted_file')
        submitted_image = request.FILES.get('submitted_image')
        demo_student = get_demo_user(User.ROLE_STUDENT)
        Submission.objects.update_or_create(
            assignment=assignment,
            student=demo_student,
            defaults={'submitted_file': submitted_file, 'submitted_image': submitted_image}
        )
        return redirect('assignment_detail', assignment_id=assignment.id)
    return render(request, 'assignment_submit.html', {'assignment': assignment})


def assignment_submissions(request, assignment_id):
    if get_current_role(request) not in [User.ROLE_TEACHER, User.ROLE_ADMIN]:
        return HttpResponseForbidden()
    demo_teacher = get_demo_user(User.ROLE_TEACHER)
    assignment = get_object_or_404(Assignment, id=assignment_id, created_by=demo_teacher)
    submissions = assignment.submissions.select_related('student').all()
    return render(request, 'assignment_submissions.html', {'assignment': assignment, 'submissions': submissions})


def parent_child_overview(request):
    if get_current_role(request) != User.ROLE_PARENT:
        return HttpResponseForbidden()
    parent_user = get_demo_user(User.ROLE_PARENT)
    child = parent_user.parent_profile.child if parent_user and hasattr(parent_user, 'parent_profile') else None
    assignments = Assignment.objects.all().order_by('-created_at')
    completed_ids = Submission.objects.filter(student=child.user).values_list('assignment_id', flat=True) if child else []
    return render(request, 'parent_child_overview.html', {
        'child': child,
        'assignments': assignments,
        'completed_ids': set(completed_ids)
    })


def doubts(request):
    if request.method == 'POST':
        subject = request.POST.get('subject')
        demo_student = get_demo_user(User.ROLE_STUDENT)
        thread = DoubtThread.objects.create(subject=subject, student=demo_student)
        return redirect('doubt_thread', thread_id=thread.id)
    threads = DoubtThread.objects.order_by('-created_at')[:50]
    return render(request, 'doubts.html', {'threads': threads})


def doubt_thread(request, thread_id):
    thread = get_object_or_404(DoubtThread, id=thread_id)
    if request.method == 'POST':
        text = request.POST.get('text')
        demo_user = get_demo_user(get_current_role(request)) or get_demo_user(User.ROLE_STUDENT)
        DoubtMessage.objects.create(thread=thread, sender=demo_user, text=text)
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'ok': True})
        return redirect('doubt_thread', thread_id=thread.id)
    messages = thread.messages.select_related('sender').order_by('created_at')
    return render(request, 'doubt_thread.html', {'thread': thread, 'messages': messages})


def chatbot_answer(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)
    question = (request.POST.get('q') or '').lower()
    answer = "I'm a simple helper. Please ask about: deadline, how to submit, where to find notes."
    if 'deadline' in question or 'due' in question:
        answer = 'Check the assignment detail page; due dates are shown under the title.'
    elif 'submit' in question:
        answer = 'Open an assignment and click the Submit button to upload your work.'
    elif 'notes' in question or 'pdf' in question:
        answer = 'Notes and files are attached on the assignment detail page for download.'
    return JsonResponse({'answer': answer})


def switch_role(request):
    if request.method == 'POST':
        role = (request.POST.get('role') or 'student').strip()
        if role in ['student', 'teacher', 'parent', 'admin']:
            request.session['demo_role'] = role
    return redirect('dashboard')


# Create your views here.

from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('role/switch/', views.switch_role, name='switch_role'),

    # Teacher
    path('assignments/new/', views.assignment_create, name='assignment_create'),
    path('assignments/<int:assignment_id>/submissions/', views.assignment_submissions, name='assignment_submissions'),

    # Student
    path('assignments/', views.assignment_list, name='assignment_list'),
    path('assignments/<int:assignment_id>/', views.assignment_detail, name='assignment_detail'),
    path('assignments/<int:assignment_id>/submit/', views.assignment_submit, name='assignment_submit'),

    # Parent
    path('parent/child/', views.parent_child_overview, name='parent_child_overview'),

    # Doubts / Chat
    path('doubts/', views.doubts, name='doubts'),
    path('doubts/<int:thread_id>/', views.doubt_thread, name='doubt_thread'),
    path('chatbot/answer/', views.chatbot_answer, name='chatbot_answer'),
]



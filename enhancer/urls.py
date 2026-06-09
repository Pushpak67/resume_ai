from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('upload/', views.upload_resume, name='upload_resume'),
    path('logout/', views.logout_view, name='logout'),

   path(
    "analyze/<int:resume_id>/",
    views.analyze_resume,
    name="analyze_resume"
),
]
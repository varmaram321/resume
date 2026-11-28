from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile_view, name="profile"),
    path("profile/education/add/", views.education_add, name="education_add"),
    path("profile/skills/add/", views.skill_add, name="skill_add"),
    path("profile/projects/add/", views.project_add, name="project_add"),
    path("profile/certifications/add/", views.certification_add, name="certification_add"),
    path("profile/experience/add/", views.experience_add, name="experience_add"),
    path("resumes/", views.resume_list, name="resume_list"),
    path("resumes/create/", views.resume_create, name="resume_create"),
    path("resumes/<int:pk>/", views.resume_detail, name="resume_detail"),
    path("resumes/<int:pk>/download/", views.resume_download, name="resume_download"),
    path("resumes/<int:pk>/edit/", views.resume_edit, name="resume_edit"),
    path("resumes/<int:pk>/delete/", views.resume_delete, name="resume_delete"),
    path("profile/<str:kind>/<int:pk>/edit/", views.record_edit, name="record_edit"),
    path("profile/<str:kind>/<int:pk>/delete/", views.record_delete, name="record_delete"),
    path("templates/", views.template_gallery, name="template_gallery"),
    path("ats/", views.ats_checker, name="ats_checker"),
    path("career/", views.career_center, name="career_center"),
    path("ai/assistant/", views.ai_assistant, name="ai_assistant"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

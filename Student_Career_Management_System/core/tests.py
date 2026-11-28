from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import StudentProfile, ResumeTemplate, Resume

class StudentFlowTests(TestCase):
    def test_registration_creates_profile(self):
        response = self.client.post(reverse("register"), {
            "username":"student1", "first_name":"Student", "email":"student@example.com",
            "password1":"A-Strong-Pass-123!", "password2":"A-Strong-Pass-123!"
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="student1")
        self.assertTrue(StudentProfile.objects.filter(user=user).exists())

    def test_student_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_resume_is_user_scoped(self):
        one = User.objects.create_user("one", password="StrongPass123!")
        two = User.objects.create_user("two", password="StrongPass123!")
        resume = Resume.objects.create(user=one, title="Private CV")
        self.client.login(username="two", password="StrongPass123!")
        response = self.client.get(reverse("resume_detail", args=[resume.pk]))
        self.assertEqual(response.status_code, 404)

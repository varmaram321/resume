from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    full_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=25, blank=True)
    location = models.CharField(max_length=120, blank=True)
    headline = models.CharField(max_length=180, blank=True)
    degree = models.CharField(max_length=120, blank=True)
    institution = models.CharField(max_length=180, blank=True)
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    target_role = models.CharField(max_length=120, blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    languages = models.CharField(max_length=250, blank=True, help_text="Separate languages with commas")
    about = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.full_name or self.user.username

class Education(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="education")
    institution = models.CharField(max_length=180)
    qualification = models.CharField(max_length=140)
    field_of_study = models.CharField(max_length=140, blank=True)
    start_year = models.PositiveIntegerField(null=True, blank=True)
    end_year = models.PositiveIntegerField(null=True, blank=True)
    grade = models.CharField(max_length=40, blank=True)
    details = models.TextField(blank=True)
    def __str__(self): return f"{self.qualification} - {self.institution}"

class Skill(models.Model):
    LEVELS = [("Beginner","Beginner"),("Intermediate","Intermediate"),("Advanced","Advanced")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=60, blank=True)
    level = models.CharField(max_length=20, choices=LEVELS, default="Intermediate")
    def __str__(self): return self.name

class StudentProject(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="projects")
    title = models.CharField(max_length=160)
    description = models.TextField()
    technologies = models.CharField(max_length=250, blank=True)
    project_url = models.URLField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    def __str__(self): return self.title

class Certification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="certifications")
    name = models.CharField(max_length=160)
    issuer = models.CharField(max_length=140, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    credential_url = models.URLField(blank=True)
    def __str__(self): return self.name

class Experience(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="experiences")
    role = models.CharField(max_length=140)
    organization = models.CharField(max_length=160)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    def __str__(self): return f"{self.role} - {self.organization}"

class ResumeTemplate(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    suitable_roles = models.CharField(max_length=300, blank=True)
    ats_friendly = models.BooleanField(default=True)
    layout = models.CharField(max_length=30, default="classic")
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Resume(models.Model):
    MODES = [("manual","Manual"),("guided","AI Guided")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="resumes")
    title = models.CharField(max_length=150)
    target_role = models.CharField(max_length=120, blank=True)
    template = models.ForeignKey(ResumeTemplate, null=True, blank=True, on_delete=models.SET_NULL)
    mode = models.CharField(max_length=20, choices=MODES, default="manual")
    summary = models.TextField(blank=True)
    objective = models.TextField(blank=True)
    custom_content = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.title

class ResumeTemplateUsage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    template = models.ForeignKey(ResumeTemplate, on_delete=models.CASCADE)
    resume = models.ForeignKey(Resume, null=True, blank=True, on_delete=models.SET_NULL)
    used_at = models.DateTimeField(auto_now_add=True)

class ATSReport(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    filename = models.CharField(max_length=255, blank=True)
    score = models.PositiveSmallIntegerField(default=0)
    findings = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class AIInteraction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prompt_type = models.CharField(max_length=80)
    user_prompt = models.TextField(blank=True)
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ActivityLog(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=120)
    detail = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

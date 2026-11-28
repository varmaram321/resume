from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import StudentProfile, Education, Skill, StudentProject, Certification, Experience, Resume

class RegisterForm(UserCreationForm):
    username = forms.CharField(
        min_length=8,
        max_length=150,
        help_text="Use at least 8 characters.",
        widget=forms.TextInput(attrs={
            "autocomplete": "username",
            "placeholder": "Choose a username (8+ characters)",
            "minlength": "8",
        }),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            "autocomplete": "email",
            "placeholder": "you@example.com",
        }),
    )
    first_name = forms.CharField(
        max_length=60,
        required=True,
        widget=forms.TextInput(attrs={
            "autocomplete": "given-name",
            "placeholder": "Your first name",
        }),
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if len(username) < 8:
            raise forms.ValidationError("Username must contain at least 8 characters.")
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        if commit: user.save()
        return user

class ProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        exclude = ("user", "updated_at")
        widgets = {"about": forms.Textarea(attrs={"rows": 4})}

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        exclude = ("user",)

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        exclude = ("user",)

class ProjectForm(forms.ModelForm):
    class Meta:
        model = StudentProject
        exclude = ("user",)

class CertificationForm(forms.ModelForm):
    class Meta:
        model = Certification
        exclude = ("user",)

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        exclude = ("user",)

class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ("title", "target_role", "template", "mode", "summary", "objective")
        widgets = {"summary": forms.Textarea(attrs={"rows": 4}), "objective": forms.Textarea(attrs={"rows": 3})}

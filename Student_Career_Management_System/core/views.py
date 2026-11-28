import io, re
from collections import Counter
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import *
from .models import *
from .ai import generate_ai_text

def log_activity(user, action, detail=""):
    ActivityLog.objects.create(user=user if user.is_authenticated else None, action=action, detail=detail)

def home(request):
    return render(request, "core/home.html")

def register_view(request):
    if request.user.is_authenticated: return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        StudentProfile.objects.create(user=user, full_name=user.first_name)
        login(request, user)
        log_activity(user, "Registered")
        messages.success(request, "Welcome! Your student workspace is ready.")
        return redirect("dashboard")
    return render(request, "core/auth.html", {"form": form, "mode": "register"})

def login_view(request):
    if request.user.is_authenticated: return redirect("dashboard")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            log_activity(user, "Logged in")
            return redirect("dashboard")
        messages.error(request, "Username or password is incorrect.")
    return render(request, "core/auth.html", {"mode": "login"})

def logout_view(request):
    if request.user.is_authenticated: log_activity(request.user, "Logged out")
    logout(request)
    return redirect("home")

@login_required
def dashboard(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    if not request.session.get("greeted"):
        request.session["greeted"] = True
    context = {
        "profile": profile, "resume_count": request.user.resumes.count(),
        "project_count": request.user.projects.count(), "skill_count": request.user.skills.count(),
        "cert_count": request.user.certifications.count(),
        "recent_resumes": request.user.resumes.order_by("-updated_at")[:4],
        "greeting": f"Welcome back, {profile.full_name or request.user.first_name or request.user.username}!",
    }
    return render(request, "core/dashboard.html", context)

@login_required
def profile_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save(); messages.success(request, "Profile updated."); log_activity(request.user, "Updated profile")
        return redirect("profile")
    return render(request, "core/profile.html", {"form": form, "education": request.user.education.all(),
        "skills": request.user.skills.all(), "projects": request.user.projects.all(),
        "certifications": request.user.certifications.all(), "experiences": request.user.experiences.all()})

def add_record(request, form_class, template_title, redirect_name):
    form = form_class(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.user = request.user; obj.save()
        messages.success(request, f"{template_title} added."); log_activity(request.user, f"Added {template_title}")
        return redirect(redirect_name)
    return render(request, "core/simple_form.html", {"form": form, "title": f"Add {template_title}"})

@login_required
def education_add(request): return add_record(request, EducationForm, "Education", "profile")
@login_required
def skill_add(request): return add_record(request, SkillForm, "Skill", "profile")
@login_required
def project_add(request): return add_record(request, ProjectForm, "Project", "profile")
@login_required
def certification_add(request): return add_record(request, CertificationForm, "Certification", "profile")
@login_required
def experience_add(request): return add_record(request, ExperienceForm, "Experience", "profile")

@login_required
def resume_list(request):
    return render(request, "core/resume_list.html", {"resumes": request.user.resumes.select_related("template").order_by("-updated_at")})

@login_required
def resume_create(request):
    form = ResumeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        resume = form.save(commit=False); resume.user = request.user; resume.save()
        if resume.template: ResumeTemplateUsage.objects.create(user=request.user, template=resume.template, resume=resume)
        log_activity(request.user, "Created resume", resume.title)
        messages.success(request, "Resume created. Review the preview and download your PDF.")
        return redirect("resume_detail", pk=resume.pk)
    return render(request, "core/resume_create.html", {"form": form})

@login_required
def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    return render(request, "core/resume_detail.html", {"resume": resume, "profile": profile,
        "education": request.user.education.all(), "skills": request.user.skills.all(),
        "projects": request.user.projects.all(), "certifications": request.user.certifications.all(),
        "experiences": request.user.experiences.all()})

@login_required
def resume_download(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], textColor=colors.HexColor("#7652A5"), spaceBefore=12))
    story = [Paragraph(profile.full_name or request.user.get_full_name() or request.user.username, styles["Title"])]
    contact = " | ".join(x for x in [request.user.email, profile.phone, profile.location, profile.linkedin_url, profile.github_url, profile.portfolio_url] if x)
    if contact: story += [Paragraph(contact, styles["Normal"]), Spacer(1, 8)]
    story += [Paragraph(resume.title, styles["Heading2"])]
    if resume.target_role: story.append(Paragraph(resume.target_role, styles["Italic"]))
    if resume.summary: story += [Paragraph("Professional Summary", styles["Section"]), Paragraph(resume.summary, styles["BodyText"])]
    if resume.objective: story += [Paragraph("Career Objective", styles["Section"]), Paragraph(resume.objective, styles["BodyText"])]
    def section(title, rows):
        if rows:
            story.append(Paragraph(title, styles["Section"]))
            for item in rows: story.append(Paragraph(item, styles["BodyText"]))
    section("Education", [f"<b>{e.qualification}</b> — {e.institution} ({e.start_year or ''}–{e.end_year or 'Present'}) {e.grade}" for e in request.user.education.all()])
    section("Skills", [", ".join(s.name for s in request.user.skills.all())] if request.user.skills.exists() else [])
    section("Projects", [f"<b>{p.title}</b> — {p.description} <i>{p.technologies}</i>" for p in request.user.projects.all()])
    section("Experience", [f"<b>{e.role}</b>, {e.organization} — {e.description}" for e in request.user.experiences.all()])
    section("Certifications", [f"{c.name} — {c.issuer}" for c in request.user.certifications.all()])
    doc.build(story)
    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{re.sub(r"[^a-zA-Z0-9_-]", "_", resume.title)}.pdf"'
    log_activity(request.user, "Downloaded resume", resume.title)
    return response

@login_required
def template_gallery(request):
    templates = ResumeTemplate.objects.filter(is_active=True)
    return render(request, "core/template_gallery.html", {"templates": templates})

def extract_resume_text(upload):
    name = upload.name.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(upload)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        from docx import Document
        doc = Document(upload)
        return "\n".join(p.text for p in doc.paragraphs)
    if name.endswith(".txt"):
        return upload.read().decode("utf-8", errors="ignore")
    raise ValueError("Upload a PDF, DOCX, or TXT file.")

@login_required
def ats_checker(request):
    report = None
    if request.method == "POST" and request.FILES.get("resume_file"):
        file = request.FILES["resume_file"]
        try:
            text = extract_resume_text(file)
            target = request.POST.get("target_role", "").strip()
            terms = ["summary", "education", "skills", "projects", "experience", "certifications", "email", "phone"]
            lower = text.lower()
            found = [t for t in terms if t in lower]
            missing = [t for t in terms if t not in lower]
            score = min(100, int((len(found) / len(terms)) * 75 + min(len(text) / 1800, 1) * 15 + (10 if target else 0)))
            findings = {"found_sections": found, "missing_sections": missing,
                "word_count": len(text.split()), "target_role": target,
                "suggestions": ["Use standard headings such as Education, Skills, Projects and Experience.",
                "Use concise bullet points beginning with action verbs.", "Include relevant keywords from the target job description only when accurate.",
                "Keep formatting simple and check that contact details are selectable text."]}
            saved = ATSReport.objects.create(user=request.user, filename=file.name, score=score, findings=findings)
            report = saved
            log_activity(request.user, "Ran ATS check", file.name)
        except Exception as exc:
            messages.error(request, str(exc))
    return render(request, "core/ats.html", {"report": report, "reports": ATSReport.objects.filter(user=request.user)[:5]})

@login_required
def career_center(request):
    answer = None
    if request.method == "POST":
        task = request.POST.get("task", "career plan")
        prompt = request.POST.get("prompt", "")
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        context = {"name": profile.full_name, "degree": profile.degree, "target_role": profile.target_role,
            "skills": list(request.user.skills.values_list("name", flat=True)),
            "projects": list(request.user.projects.values_list("title", flat=True)),
            "education": list(request.user.education.values_list("qualification", flat=True))}
        answer, source = generate_ai_text(task, context, prompt)
        AIInteraction.objects.create(user=request.user, prompt_type=task, user_prompt=prompt, response=answer)
    return render(request, "core/career.html", {"answer": answer})

@login_required
@require_POST
def ai_assistant(request):
    task = request.POST.get("task", "resume improvement")
    prompt = request.POST.get("prompt", "")
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    context = {"name": profile.full_name, "degree": profile.degree, "target_role": profile.target_role,
        "skills": list(request.user.skills.values_list("name", flat=True)),
        "projects": list(request.user.projects.values_list("title", flat=True)),
        "certifications": list(request.user.certifications.values_list("name", flat=True))}
    answer, source = generate_ai_text(task, context, prompt)
    AIInteraction.objects.create(user=request.user, prompt_type=task, user_prompt=prompt, response=answer)
    return render(request, "core/partials/ai_answer.html", {"answer": answer, "source": source})


@login_required
def resume_edit(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    form = ResumeForm(request.POST or None, instance=resume)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Resume updated.")
        log_activity(request.user, "Updated resume", resume.title)
        return redirect("resume_detail", pk=resume.pk)
    return render(request, "core/resume_create.html", {"form": form, "editing": True, "resume": resume})

@login_required
@require_POST
def resume_delete(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    title = resume.title
    resume.delete()
    messages.success(request, "Resume deleted.")
    log_activity(request.user, "Deleted resume", title)
    return redirect("resume_list")

RECORD_CONFIG = {
    "education": (Education, EducationForm, "Education"),
    "skill": (Skill, SkillForm, "Skill"),
    "project": (StudentProject, ProjectForm, "Project"),
    "certification": (Certification, CertificationForm, "Certification"),
    "experience": (Experience, ExperienceForm, "Experience"),
}

@login_required
def record_edit(request, kind, pk):
    if kind not in RECORD_CONFIG:
        from django.http import Http404
        raise Http404
    model, form_class, label = RECORD_CONFIG[kind]
    obj = get_object_or_404(model, pk=pk, user=request.user)
    form = form_class(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{label} updated.")
        return redirect("profile")
    return render(request, "core/simple_form.html", {"form": form, "title": f"Edit {label}"})

@login_required
@require_POST
def record_delete(request, kind, pk):
    if kind not in RECORD_CONFIG:
        from django.http import Http404
        raise Http404
    model, form_class, label = RECORD_CONFIG[kind]
    obj = get_object_or_404(model, pk=pk, user=request.user)
    obj.delete()
    messages.success(request, f"{label} deleted.")
    return redirect("profile")

@login_required
@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    context = {"students": User.objects.filter(is_staff=False).count(),
        "resumes": Resume.objects.count(), "projects": StudentProject.objects.count(),
        "ats_checks": ATSReport.objects.count(),
        "popular_templates": ResumeTemplate.objects.annotate(uses=Count("resumetemplateusage")).order_by("-uses")[:6],
        "recent_activity": ActivityLog.objects.select_related("user").order_by("-created_at")[:15],
        "recent_users": User.objects.filter(is_staff=False).order_by("-date_joined")[:10]}
    return render(request, "core/admin_dashboard.html", context)

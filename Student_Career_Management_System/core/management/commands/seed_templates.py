from django.core.management.base import BaseCommand
from core.models import ResumeTemplate
DATA = [
("ATS Classic","ats-classic","Clean single-column layout for ATS parsing and most entry-level applications.","All roles","classic"),
("Software Developer","software-developer","Technical-first layout emphasizing projects, programming languages and GitHub.","Software Developer, Backend Developer, Full Stack","technical"),
("Data & Analytics","data-analytics","Highlights analytical tools, data projects, coursework and measurable outcomes.","Data Analyst, Data Engineer, BI Analyst","technical"),
("Internship Starter","internship-starter","Education and projects are prioritized for students with limited work experience.","Internships, Fresher","classic"),
("Creative Portfolio","creative-portfolio","A more expressive layout for visual and design-oriented roles. Check employer ATS requirements first.","UI UX, Motion Graphics, Video Editor, Designer","creative"),
("Academic CV","academic-cv","Emphasizes education, research, presentations, publications and certifications.","Research, Academic","academic"),
("Two Column Modern","two-column-modern","Compact two-column design for human-reviewed applications; may be less ATS robust.","General","two-column"),
]
class Command(BaseCommand):
    help = "Create the starter resume template catalogue"
    def handle(self, *args, **kwargs):
        for name, slug, desc, roles, layout in DATA:
            ResumeTemplate.objects.update_or_create(slug=slug, defaults={"name":name,"description":desc,"suitable_roles":roles,"layout":layout,"ats_friendly":layout not in ["creative","two-column"]})
        self.stdout.write(self.style.SUCCESS("Starter templates are ready."))

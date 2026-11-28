from django.contrib import admin
from .models import *
admin.site.site_header = "CareerCompass Administration"
admin.site.site_title = "CareerCompass Admin"
admin.site.register(StudentProfile)
admin.site.register(Education)
admin.site.register(Skill)
admin.site.register(StudentProject)
admin.site.register(Certification)
admin.site.register(Experience)
admin.site.register(ResumeTemplate)
admin.site.register(Resume)
admin.site.register(ResumeTemplateUsage)
admin.site.register(ATSReport)
admin.site.register(AIInteraction)
admin.site.register(ActivityLog)

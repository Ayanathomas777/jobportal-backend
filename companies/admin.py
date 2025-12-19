from django.contrib import admin
from .models import CompanyProfile, Job

@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "location", "website", "created_at")
    search_fields = ("name", "location", "user__username")
    list_filter = ("created_at",)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "posted_by", "vacancy", "experience_required", "created_at")
    search_fields = ("title", "posted_by__username", "skills_required")
    list_filter = ("created_at",)

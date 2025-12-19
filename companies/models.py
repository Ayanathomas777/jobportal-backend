from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model

from django.conf import settings

class CompanyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="company_profile")
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255,blank=True)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="company_logos/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    overview = models.TextField(blank=True, null=True)
    about = models.TextField(blank=True, null=True)
    industry = models.CharField(max_length=255, blank=True, null=True)
    company_size = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    founded_year = models.CharField(max_length=50, blank=True, null=True)
    headquarters = models.CharField(max_length=255, blank=True, null=True)
    specialties = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return self.name


class Job(models.Model):
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="jobs")
    company_name=models.CharField(max_length=200,blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    skills_required = models.TextField()
    vacancy = models.PositiveIntegerField()
    experience_required = models.CharField(max_length=100)
    application_deadline = models.DateField(null=True)
    location=models.CharField(max_length=255,blank=True)
    job_type=models.CharField(max_length=50,blank=True)
    salary_range=models.CharField(max_length=100,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return self.title




class JobApplication(models.Model):
    job = models.ForeignKey("Job", on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="applications")
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)
    cover_letter = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.applicant.username} applied for {self.job.title}"



User = get_user_model()

class Event(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="events")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} by {self.posted_by.username}"


class EventImage(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="event_images/")

    def __str__(self):
        return f"Image for {self.event.title}"
    



class EventLike(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="event_likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "user")  # prevent duplicate likes

    def __str__(self):
        return f"{self.user.username} liked {self.event.title}"
    

class Comment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    event = models.ForeignKey("companies.Event", on_delete=models.CASCADE, related_name="comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.event.title}"

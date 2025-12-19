from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

# class UserProfile(models.Model):
#     ROLE_CHOICES = (
#         ('jobseeker', 'Job Seeker'),
#         ('employer', 'Employer'),
#         ('company', 'Company'),
#     )
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     role = models.CharField(max_length=20, choices=ROLE_CHOICES)

     
#     phone = models.CharField(max_length=20, blank=True)
#     skills = models.TextField(blank=True)      
#     address = models.TextField(blank=True)
#     photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)

    
    
    
#     def __str__(self):
#         return f"{self.user.email} profile"
    
#     def __str__(self):
#         return f"{self.user.email} ({self.role})"


class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('jobseeker', 'Job Seeker'),
        ('employer', 'Employer'),
        ('company', 'Company'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Basic fields
    phone = models.CharField(max_length=20, blank=True)
    about = models.TextField(blank=True)
    dob = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=120, blank=True)
    languages = models.CharField(max_length=250, blank=True)

    # File uploads
    photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    cover_photo=models.ImageField(upload_to="cover_photos/",blank=True,null=True)
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)

    # JSON fields (lists/objects)
    skills = models.TextField(blank=True, null=True, default=list)
    education = models.TextField(blank=True, null=True, default=list)
    experience = models.TextField(blank=True, null=True, default=list)
    projects = models.TextField(blank=True, null=True, default=list)

    # Links
    github_url = models.URLField(blank=True, null=True)
    portfolio_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.email} ({self.role})"






class OTP(models.Model):
    PURPOSE_CHOICES = [
        ('signup','Signup'),
        ('reset','ResetPassword'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otps')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    purpose = models.CharField(max_length=10,choices=PURPOSE_CHOICES,default='signup')

    def is_expired(self, minutes=10):
        return timezone.now() > self.created_at + timedelta(minutes=minutes)

    def __str__(self):
        return f"OTP {self.code} for {self.user.email} - used:{self.is_used}"


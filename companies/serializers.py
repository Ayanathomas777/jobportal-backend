from rest_framework import serializers
from .models import CompanyProfile, Job,JobApplication,Event,EventImage,Comment


class CompanyProfileSerializer(serializers.ModelSerializer):
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email', read_only=True)
    name=serializers.CharField(required=False)
    logo=serializers.ImageField(required=False, allow_null = True, use_url=True)

    class Meta:
        model = CompanyProfile
        fields = '__all__'
        read_only_fields = ['user','email']


    def get_followers_count(self, obj):
        return obj.user.followers.filter(status="accepted").count()

    def get_following_count(self, obj):
        return obj.user.following.filter(status="accepted").count()


# class JobSerializer(serializers.ModelSerializer):
#     applications_count=serializers.SerializerMethodField()

#     class Meta:
#         model = Job
#         fields = ["id", "title", "description", "skills_required", "vacancy", "experience_required","application_deadline", "created_at","applications_count"]

    
#     def get_applications_count(self, obj):
#         return obj.applications.count()


# serializers.py
# class JobSerializer(serializers.ModelSerializer):
#     applications_count = serializers.SerializerMethodField()
#     posted_by = serializers.ReadOnlyField(source='posted_by.id')        # id of poster
#     posted_by_username = serializers.ReadOnlyField(source='posted_by.username')  # optional
#     # if you want company_name to be auto-set, keep writable too.
    
#     class Meta:
#         model = Job
#         fields = [
#             "id", "posted_by", "posted_by_username", 
#             "title", "description", "skills_required", "vacancy",
#             "experience_required", "application_deadline", "location",
#             "job_type", "salary_range", "created_at", "applications_count"
#         ]
#         read_only_fields = ["id", "created_at", "applications_count", "posted_by", "posted_by_username"]
    
#     def get_applications_count(self, obj):
#         return obj.applications.count()  # assuming reverse relation exists





# class JobSerializer(serializers.ModelSerializer):
#     applications_count = serializers.SerializerMethodField()
#     posted_by = serializers.ReadOnlyField(source='posted_by.id')
#     posted_by_username = serializers.ReadOnlyField(source='posted_by.username')

#     class Meta:
#         model = Job
#         fields = [
#             "id", "posted_by", "posted_by_username", "company_name",
#             "title", "description", "skills_required", "vacancy",
#             "experience_required", "application_deadline", "location",
#             "job_type", "salary_range", "created_at", "applications_count"
#         ]
#         read_only_fields = [
#             "id", "created_at", "applications_count", "posted_by",
#             "posted_by_username", "company_name"
#         ]

#     def get_applications_count(self, obj):
#         return obj.applications.count() if hasattr(obj, 'applications') else 0



class JobSerializer(serializers.ModelSerializer):
    applications_count = serializers.SerializerMethodField()
    posted_by = serializers.ReadOnlyField(source='posted_by.id')
    posted_by_username = serializers.ReadOnlyField(source='posted_by.username')
    company_or_employer_name = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = [
            "id", "posted_by", "posted_by_username", "company_or_employer_name",
            "title", "description", "skills_required", "vacancy",
            "experience_required", "application_deadline", "location",
            "job_type", "salary_range", "created_at", "applications_count"
        ]
        read_only_fields = [
            "id", "created_at", "applications_count", "posted_by",
            "posted_by_username", "company_or_employer_name"
        ]

    def get_applications_count(self, obj):
        return obj.applications.count() if hasattr(obj, 'applications') else 0

    def get_company_or_employer_name(self, obj):
        """
        Returns:
          - company name if company user posted the job
          - employer name if employer posted
          - username otherwise
        """
        user = obj.posted_by

        # Check for company profile
        if hasattr(user, "company_profile"):
            return user.company_profile.name  # Company name

        # Check for user profile (employer)
        if hasattr(user, "userprofile"):
            if user.userprofile.role == "employer":
                return user.username  # or user.first_name if you store names separately

        # Default fallback
        return user.username










class JobApplicationSerializer(serializers.ModelSerializer):
    applicant_name = serializers.CharField(source="applicant.username", read_only=True)
    job_title = serializers.CharField(source="job.title", read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            "id",
            "job",
            "job_title",
            "applicant",
            "applicant_name",
            "resume",
            "cover_letter",
            "applied_at",
        ]
        read_only_fields = ["applicant", "applied_at"]

class EventImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventImage
        fields = ["id", "image"]


class EventSerializer(serializers.ModelSerializer):
    images = EventImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=serializers.ImageField(max_length=1000000, allow_empty_file=False, use_url=False),
        write_only=True,
        required=False
    )
    likes_count=serializers.SerializerMethodField(read_only=True)
    comment_count=serializers.IntegerField(source="comments.count",read_only=True)
    class Meta:
        model = Event
        fields = ["id", "title", "description", "posted_by", "created_at", "updated_at", "images", "uploaded_images","likes_count","comment_count"]
        read_only_fields = ["posted_by", "created_at", "updated_at", "images","likes_count","comment_count"]

    def get_likes_count(self, obj):
        return obj.likes.count()   

    def create(self, validated_data):
        uploaded_images = validated_data.pop("uploaded_images", [])
        event = Event.objects.create(posted_by=self.context["request"].user, **validated_data)
        for image in uploaded_images:
            EventImage.objects.create(event=event, image=image)
        return event

    def update(self, instance, validated_data):
        uploaded_images = validated_data.pop("uploaded_images", [])
        instance.title = validated_data.get("title", instance.title)
        instance.description = validated_data.get("description", instance.description)
        instance.save()

        # If new images uploaded, add them
        for image in uploaded_images:
            EventImage.objects.create(event=instance, image=image)
        return instance
    

class CommentSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")  # display username instead of id

    class Meta:
        model = Comment
        fields = ["id", "user", "event", "content", "created_at", "updated_at"]
        read_only_fields = ["id", "user", "event", "created_at", "updated_at"]
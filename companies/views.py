from rest_framework import generics, permissions, viewsets
from .models import CompanyProfile, Job,JobApplication,Event,EventImage,EventLike,Comment
from .serializers import CommentSerializer, CompanyProfileSerializer, JobSerializer,JobApplicationSerializer,EventSerializer,EventImageSerializer
from .permissions import IsCommentOwnerOrEventOwnerOrReadOnly, IsEmployerOrCompany, IsOwnerOrReadOnly
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework import status
from .permissions import IsOwnerOrReadOnly
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import MultiPartParser,FormParser,JSONParser
from rest_framework import filters
# ------------------- Company Profile Views -------------------






class CompanyProfileListView(generics.ListAPIView):
    queryset = CompanyProfile.objects.all()
    serializer_class = CompanyProfileSerializer
    permission_classes = [permissions.AllowAny]


class CompanyProfileCreateView(generics.CreateAPIView):
    serializer_class = CompanyProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user=self.request.user
        if CompanyProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError("You already have a company profile.")
        serializer.save(user=self.request.user)

        
class CompanyProfileDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CompanyProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser] 

    def get_object(self):
        # Auto-create profile if it doesn't exist
        profile, created = CompanyProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                'name': self.request.user.get_full_name() or self.request.user.username or self.request.user.email.split('@')[0],
                'location': ''  # Empty, user will fill later
            }
        )
        return profile

    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if not serializer.is_valid():
            print("Serializer Errors:", serializer.errors)  # 👈 add this line
            return Response(serializer.errors, status=400)
        serializer.save()
        return Response(serializer.data)


class CompanyProfileRetrieveView(generics.RetrieveAPIView):
    queryset = CompanyProfile.objects.all()
    serializer_class = CompanyProfileSerializer
    permission_classes = [permissions.AllowAny]



class JobCreateView(generics.CreateAPIView):
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated, IsEmployerOrCompany]

    def perform_create(self, serializer):
        user = self.request.user
        company_name = ""
        # safely get company name from user profile if exists
        try:
            company_name = user.userprofile.company_name
        except Exception:
            company_name = getattr(user, 'company_name', '')  # fallback

        serializer.save(posted_by=user, company_name=company_name)



class JobListView(generics.ListCreateAPIView):
    queryset = Job.objects.all().order_by('-created_at')
    serializer_class = JobSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'skills_required', 'company_name']
    ordering_fields = ['created_at', 'application_deadline']

    def get_queryset(self):
        qs = Job.objects.all().order_by('-created_at')
        posted_by = self.request.query_params.get('posted_by')
        if posted_by:
            qs = qs.filter(posted_by__id=posted_by)
        return qs

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated(), IsEmployerOrCompany()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        user = self.request.user

        # ✅ automatically assign display name
        if hasattr(user, 'userprofile') and getattr(user.userprofile, 'company_name', None):
            company_name = user.userprofile.company_name  # for company
        else:
            company_name = user.username  # for individual employer

        serializer.save(posted_by=user, company_name=company_name)


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsOwnerOrReadOnly]






class JobApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.userprofile.role == "jobseeker":
            
            return JobApplication.objects.filter(applicant=user)

        elif user.userprofile.role in ["company", "employer"]:
            
            return JobApplication.objects.filter(job__posted_by=user)

        return JobApplication.objects.none()

    def perform_create(self, serializer):
        
        if self.request.user.userprofile.role != "jobseeker":
            raise PermissionDenied("Only jobseekers can apply for jobs.")
        serializer.save(applicant=self.request.user)



class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all().order_by("-created_at")
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]



class EventImageDeleteView(generics.DestroyAPIView):
    queryset = EventImage.objects.all()
    serializer_class = EventImageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_destroy(self, instance):
        # Only event creator can delete its images
        if instance.event.posted_by != self.request.user:
            raise PermissionDenied("You cannot delete images from events you did not create.")
        instance.delete()


       
class EventLikeToggleView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)
        user = request.user

        # Check if already liked
        like = EventLike.objects.filter(event=event, user=user).first()
        if like:
            like.delete()
            return Response({"message": "Event disliked"}, status=status.HTTP_200_OK)
        else:
            EventLike.objects.create(event=event, user=user)
            return Response({"message": "Event liked"}, status=status.HTTP_201_CREATED) 


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        event_id = self.kwargs["event_id"]
        return Comment.objects.filter(event_id=event_id).order_by("-created_at")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            "message": "Comments fetched successfully",
            "event_id": self.kwargs["event_id"],
            "comments": serializer.data
        }, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        event_id = self.kwargs["event_id"]
        event = Event.objects.get(id=event_id)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, event=event)
        return Response({
            "message": "Comment added successfully",
            "event_id": event_id,
            "comment": serializer.data
        }, status=status.HTTP_201_CREATED)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsCommentOwnerOrEventOwnerOrReadOnly]

    def get_queryset(self):
        return Comment.objects.all()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            "message": "Comment fetched successfully",
            "comment": serializer.data
        })
    
    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        event_id = instance.event.id
        comment_id = instance.id
        self.perform_destroy(instance)
        return Response({
            "message": "Comment deleted successfully",
            "comment_id": comment_id,
            "event_id": event_id
        }, status=status.HTTP_200_OK)
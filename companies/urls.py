# companies/urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    CommentDetailView,
    CommentListCreateView,
    CompanyProfileCreateView,
    CompanyProfileDetailView,
    CompanyProfileListView,
    CompanyProfileRetrieveView,   # small helper to GET by pk (add to views.py)
    EventImageDeleteView,
    EventLikeToggleView,
    JobCreateView,
    JobListView,
    JobDetailView,
    JobApplicationViewSet,
    EventViewSet,
)

router = DefaultRouter()
# register viewsets once
router.register(r"applications", JobApplicationViewSet, basename="applications")
router.register(r"events", EventViewSet, basename="events")

urlpatterns = [
    # Company profile (list / create / my-profile / retrieve-by-pk)
    path("profiles/", CompanyProfileListView.as_view(), name="company-profile-list"),
    path("profiles/create/", CompanyProfileCreateView.as_view(), name="company-profile-create"),
    path("profiles/mycompany/", CompanyProfileDetailView.as_view(), name="company-profile-detail"),
    path("profiles/<int:pk>/", CompanyProfileRetrieveView.as_view(), name="company-profile-detail-pk"),

    # Jobs
    path("jobs/", JobListView.as_view(), name="job-list"),
    # path("jobs/create/", JobCreateView.as_view(), name="job-create"),
    path("jobs/<int:pk>/", JobDetailView.as_view(), name="job-detail"),

    # Job applications (per-job endpoints)
    path("jobs/<int:job_id>/apply/", JobApplicationViewSet.as_view({"post": "create"}), name="job-apply"),
    path("jobs/<int:job_id>/applications/", JobApplicationViewSet.as_view({"get": "list"}), name="job-applications"),

    # Event image delete (single image delete)
    path("events/images/<int:pk>/", EventImageDeleteView.as_view(), name="event-image-delete"),

    # include router URLs (applications, events list/detail etc)
    path("", include(router.urls)),

    path("events/<int:event_id>/like/", EventLikeToggleView.as_view(), name="event-like-toggle"),

    path("events/<int:event_id>/comments/", CommentListCreateView.as_view(), name="comment-list-create"),
    path("events/<int:event_id>/comments/<int:pk>/", CommentDetailView.as_view(), name="comment-detail"),

]

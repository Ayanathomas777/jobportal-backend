from rest_framework import permissions
from accounts.models import UserProfile

class IsEmployerOrCompany(permissions.BasePermission):
    """
    Allow only Employer or Company users to create jobs.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        try:
            return request.user.userprofile.role in ["employer", "company"]
        except UserProfile.DoesNotExist:
            return False


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Allow update/delete only for owners of the job/profile.
    """
    def has_object_permission(self, request, view, obj):
        # Safe methods (GET, HEAD, OPTIONS) allowed for anyone
        if request.method in permissions.SAFE_METHODS:
            return True
        # For CompanyProfile (obj.user)
        if hasattr(obj, "user"):
            return obj.user == request.user
        # For Job (obj.posted_by)
        return obj.posted_by == request.user



class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Read permissions: everyone
        if request.method in permissions.SAFE_METHODS:
            return True
        # Write/Delete: only the owner
        return obj.posted_by == request.user
    





class IsCommentOwnerOrEventOwnerOrReadOnly(permissions.BasePermission):
    """
    - Anyone can read (GET).
    - Only comment owner can update (PUT, PATCH).
    - Comment owner OR event owner can delete (DELETE).
    """

    def has_object_permission(self, request, view, obj):
        # Safe methods → allow read-only access
        if request.method in permissions.SAFE_METHODS:
            return True

        # Update → only comment owner
        if request.method in ["PUT", "PATCH"]:
            return obj.user == request.user

        # Delete → comment owner OR event owner
        if request.method == "DELETE":
            return obj.user == request.user or obj.event.posted_by == request.user

        return False

# in urls.py
from django.urls import path
from .views import FollowViewSet

follow_list = FollowViewSet.as_view({
    "post": "create",           
})

follow_detail = FollowViewSet.as_view({
    "put": "update",            
    "delete": "destroy",         
})

urlpatterns = [
    path("follows/", follow_list, name="follow-request"),
    path("follows/<int:pk>/", follow_detail, name="follow-detail"),
    path("follows/followers/", FollowViewSet.as_view({"get": "list_followers"}), name="followers-list"),
    path("follows/following/", FollowViewSet.as_view({"get": "list_following"}), name="following-list"),
]

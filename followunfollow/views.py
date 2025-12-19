from django.shortcuts import render
# in views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Follow
from .serializers import FollowSerializer
from django.contrib.auth.models import User

class FollowViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    # 1️⃣ Send follow request
    def create(self, request):
        following_id = request.data.get("following_id")
        try:
            following = User.objects.get(id=following_id)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        if following == request.user:
            return Response({"error": "You cannot follow yourself"}, status=status.HTTP_400_BAD_REQUEST)

        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following=following
        )
        if not created:
            return Response({"message": "Already requested or following"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(FollowSerializer(follow).data, status=status.HTTP_201_CREATED)

    # 2️⃣ Accept/Reject follow request (only the target user can do this)
    def update(self, request, pk=None):
        try:
            follow = Follow.objects.get(id=pk, following=request.user)
        except Follow.DoesNotExist:
            return Response({"error": "Follow request not found"}, status=status.HTTP_404_NOT_FOUND)

        status_choice = request.data.get("status")
        if status_choice not in ["accepted", "rejected"]:
            return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)

        if status_choice == "rejected":
            follow.delete()
            return Response({"message": "Follow request rejected"}, status=status.HTTP_200_OK)

        follow.status = "accepted"
        follow.save()
        return Response(FollowSerializer(follow).data, status=status.HTTP_200_OK)

    # 3️⃣ Unfollow
    def destroy(self, request, pk=None):
        try:
            follow = Follow.objects.get(id=pk, follower=request.user, status="accepted")
        except Follow.DoesNotExist:
            return Response({"error": "You are not following this user"}, status=status.HTTP_404_NOT_FOUND)

        follow.delete()
        return Response({"message": "Unfollowed successfully"}, status=status.HTTP_200_OK)

    # 4️⃣ List my followers
    def list_followers(self, request):
        followers = Follow.objects.filter(following=request.user, status="accepted")
        return Response(FollowSerializer(followers, many=True).data)

    # 5️⃣ List who I am following
    def list_following(self, request):
        following = Follow.objects.filter(follower=request.user, status="accepted")
        return Response(FollowSerializer(following, many=True).data)


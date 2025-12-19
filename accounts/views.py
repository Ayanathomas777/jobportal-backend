# from django.shortcuts import render
# from rest_framework.views  import APIView
# from rest_framework.response import Response
# from rest_framework import status, permissions
# from .serializers import SignupSerializer, VerifyOTPSerializer, ResendOTPSerializer, SigninSerializer,ChangePasswordSerializer,ForgotPasswordSerializer,ResetPasswordSerializer
# from rest_framework.authtoken.models import Token
# from django.contrib.auth.models import User
# from django.contrib.auth.hashers import check_password
# from django.utils import timezone
# from .models import OTP
# from.utils import generate_otp, send_otp_email
# import random


# class SignupView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
#         serializer = SignupSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({"detail": "OTP sent to email."}, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class VerifyOTPView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
#         serializer = VerifyOTPSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({"detail": "Account activated. You can now login."}, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class ResendOTPView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
#         serializer = ResendOTPSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({"detail": "OTP resent to your email."}, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class SigninView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
#         serializer = SigninSerializer(data=request.data)
#         if serializer.is_valid():
#             user = serializer.validated_data['user']
#             token, created = Token.objects.get_or_create(user=user)
#             return Response({"token": token.key, "message": "Login successful."}, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





# class ChangePasswordView(APIView):
#     permission_classes = [permissions.IsAuthenticated]

#     def post(self, request):
#         serializer = ChangePasswordSerializer(data=request.data)
#         if serializer.is_valid():
#             user = request.user
#             current_password = serializer.validated_data['current_password']
#             new_password = serializer.validated_data['new_password']

#             if not user.check_password(current_password):
#                 return Response({"error": "Current password is incorrect"}, status=status.HTTP_400_BAD_REQUEST)

#             if current_password == new_password:
#                 return Response({"error": "New password cannot be same as old password"}, status=status.HTTP_400_BAD_REQUEST)

#             user.set_password(new_password)
#             user.save()
#             return Response({"detail": "Password changed successfully"}, status=status.HTTP_200_OK)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class ForgotPasswordView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
#         email = request.data.get("email")
#         if not email:
#             return Response({"error": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = User.objects.get(email=email)
#         except User.DoesNotExist:
#             return Response({"error": "No account with this email"}, status=status.HTTP_400_BAD_REQUEST)

        
#         OTP.objects.filter(user=user, is_used=False).update(is_used=True)

        
#         otp_code = generate_otp()
#         OTP.objects.create(user=user, code=otp_code)


#         send_otp_email(user.email, user.first_name, otp_code)

#         return Response({"detail": "OTP sent to your email"}, status=status.HTTP_201_CREATED)



# class ResetPasswordView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
#         serializer = ResetPasswordSerializer(data=request.data)
#         if serializer.is_valid():
#             email = serializer.validated_data['email']
#             otp = serializer.validated_data['otp']
#             new_password = serializer.validated_data['new_password']

#             try:
#                 user = User.objects.get(email=email)
#             except User.DoesNotExist:
#                 return Response({"error": "User not found"}, status=status.HTTP_400_BAD_REQUEST)

        
#             otp_obj = OTP.objects.filter(user=user, code=otp, is_used=False).order_by("-created_at").first()
#             if not otp_obj:
#                 return Response({"error": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)

    
#             user.set_password(new_password)
#             user.save()

            
#             otp_obj.is_used = True
#             otp_obj.save()

#             return Response({"detail": "Password reset successful"}, status=status.HTTP_200_OK)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



# accounts/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import OTP,UserProfile
from.serializers import MyprofileSerializer, VerifyResetOTPSerializer, VerifySignupOTPSerializer
from rest_framework.parsers import JSONParser,MultiPartParser,FormParser
from .serializers import (
    SignupSerializer,  ResendOTPSerializer, SigninSerializer,
    ChangePasswordSerializer, ForgotPasswordSerializer, ResetPasswordSerializer
)
from .utils import generate_otp, send_otp_email
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view,permission_classes

User = get_user_model()


class SignupView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "OTP sent to email."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




class ResendOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "OTP resent to your email."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




# class SigninAPIView(APIView):
#     def post(self, request):
#         serializer = SigninSerializer(data=request.data)
#         if serializer.is_valid():
#             user = serializer.validated_data['user']
#             refresh = RefreshToken.for_user(user)
#             return Response({
#                 "refresh": str(refresh),
#                 "access": str(refresh.access_token),
#             }, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



User = get_user_model()


class SigninAPIView(APIView):
    def post(self, request):
        serializer = SigninSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)

            # 🔹 Determine role:
            try:
                role = user.userprofile.role  # jobseeker / employer
            except UserProfile.DoesNotExist:
                # if no userprofile, check company
                if hasattr(user, 'company_profile'):
                    role = 'company'
                else:
                    role = None  # or "unknown"

            return Response({
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "role": role,  # ✅ return role to frontend
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)






class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            current_password = serializer.validated_data['current_password']
            new_password = serializer.validated_data['new_password']
            confirm_password = serializer.validated_data['confirm_password']

            if not user.check_password(current_password):
                return Response({"error": "Current password is incorrect"}, status=status.HTTP_400_BAD_REQUEST)

            if current_password == new_password:
                return Response({"error": "New password cannot be same as old password"}, status=status.HTTP_400_BAD_REQUEST)

            user.set_password(new_password)
            user.save()
            return Response({"detail": "Password changed successfully"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({"error": "No account with this email"}, status=status.HTTP_400_BAD_REQUEST)

            # invalidate old OTPs
            OTP.objects.filter(user=user, is_used=False).update(is_used=True)

            # generate new otp and save
            code = generate_otp()
            OTP.objects.create(user=user, code=code, purpose='reset')

            # send email (order: to_email, code, first_name)
            try:
                send_otp_email(user.email, code, user.first_name)
            except Exception as e:
                return Response({"error": f"Failed to send email: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            return Response({"detail": "OTP sent to your email"}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





class MyprofileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        serializer = MyprofileSerializer(request.user, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        serializer = MyprofileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # def put(self, request):
    #     serializer = MyprofileSerializer(
    #         request.user,
    #         data=request.data,
    #         partial=False,
    #         context={"request": request},
    #     )
    #     if serializer.is_valid():
    #         serializer.save()
    #         return Response(serializer.data, status=status.HTTP_200_OK)
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

    

class VerifySignupOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = VerifySignupOTPSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"detail": "Account activated. You can now login."},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VerifyResetOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = VerifyResetOTPSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()  # just validate, do NOT mark OTP as used
            return Response(
                {"detail": "OTP verified. You can now reset your password."},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            otp = serializer.validated_data['otp']
            new_password = serializer.validated_data['new_password']

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({"error": "User not found"}, status=status.HTTP_400_BAD_REQUEST)

            # ✅ Check OTP (latest, purpose='reset', must not be expired)
            otp_obj = OTP.objects.filter(user=user, purpose='reset').order_by("-created_at").first()
            if not otp_obj:
                return Response({"error": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)

            if otp_obj.is_expired():
                return Response({"error": "OTP expired. Please request a new one."}, status=status.HTTP_400_BAD_REQUEST)

            if otp_obj.code != otp:
                return Response({"error": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)

            # Reset password
            user.set_password(new_password)
            user.save()

            # ✅ Mark OTP as used AFTER password reset
            otp_obj.is_used = True
            otp_obj.save()

            return Response({"detail": "Password reset successful"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_profile(request):
    user = request.user
    try:
        profile = user.userprofile
        return Response({
            "role": profile.role,
            "email": user.email,
            "phone": profile.phone,
            "about": profile.about,
        })
    except UserProfile.DoesNotExist:
        if hasattr(user, 'company_profile'):
            c = user.company_profile
            return Response({
                "role": "company",
                "name": user.get_full_name() or user.username,
                "email": user.email,
                "location": c.location,
                "description": c.description,
                "website": c.website,
                "logo": c.logo.url if c.logo else None,
            })
        else:
            return Response({"detail": "Profile not found"}, status=404)
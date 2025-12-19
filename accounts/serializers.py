# from rest_framework import serializers
# from django.contrib.auth.models import User
# from .models import UserProfile, OTP
# from django.utils import timezone
# from datetime import timedelta
# import random
# from django.core.mail import send_mail
# from django.conf import settings

# def generate_otp():
#     return f"{random.randint(0, 999999):06d}"

# class SignupSerializer(serializers.Serializer):
#     first_name = serializers.CharField()
#     last_name = serializers.CharField()
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)
#     confirm_password = serializers.CharField(write_only=True)
#     role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES)

#     def validate_email(self, value):
#         qs = User.objects.filter(email=value)
#         if qs.exists() and qs.first().is_active:
#             raise serializers.ValidationError("Email already registered. Please login.")
#         return value

#     def validate(self, data):
#         if data['password'] != data['confirm_password']:
#             raise serializers.ValidationError("Passwords do not match.")
#         return data

#     def create(self, validated_data):
#         email = validated_data['email']
#         user, created = User.objects.get_or_create(
#             email=email,
#             defaults={
#                 'username': email,
#                 'first_name': validated_data['first_name'],
#                 'last_name': validated_data['last_name'],
#                 'is_active': False
#             }
#         )
#         user.first_name = validated_data['first_name']
#         user.last_name = validated_data['last_name']
#         user.is_active = False
#         user.set_password(validated_data['password'])
#         user.save()

#         profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'role': validated_data['role']})
#         profile.role = validated_data['role']
#         profile.save()

       
#         OTP.objects.filter(user=user, is_used=False).update(is_used=True)

#         code = generate_otp()
#         OTP.objects.create(user=user, code=code)

#         subject = "Your JobPortal OTP Code"
#         message = f"Hello {user.first_name},\n\nYour OTP is: {code}\nIt will expire in 10 minutes.\n\nIf you didn't request this, ignore this message."
#         send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email])

#         return user

# class VerifyOTPSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     otp = serializers.CharField()

#     def validate(self, data):
#         try:
#             user = User.objects.get(email=data['email'])
#         except User.DoesNotExist:
#             raise serializers.ValidationError("No user with this email. Please signup.")

#         otp_qs = OTP.objects.filter(user=user, is_used=False).order_by('-created_at')
#         if not otp_qs.exists():
#             raise serializers.ValidationError("No OTP found. Please request resend.")

#         otp_obj = otp_qs.first()
#         if otp_obj.is_expired():
#             raise serializers.ValidationError("OTP expired. Request a new one.")
#         if otp_obj.code != data['otp']:
#             raise serializers.ValidationError("Invalid OTP.")

#         data['user'] = user
#         data['otp_obj'] = otp_obj
#         return data

#     def save(self):
#         user = self.validated_data['user']
#         otp_obj = self.validated_data['otp_obj']
#         otp_obj.is_used = True
#         otp_obj.save()
#         user.is_active = True
#         user.save()
#         return user

# class ResendOTPSerializer(serializers.Serializer):
#     email = serializers.EmailField()

#     def validate_email(self, value):
#         try:
#             user = User.objects.get(email=value)
#         except User.DoesNotExist:
#             raise serializers.ValidationError("No account with this email. Please signup first.")
#         if user.is_active:
#             raise serializers.ValidationError("Account already active. Please login.")
#         since = timezone.now() - timedelta(minutes=30)
#         recent_count = OTP.objects.filter(user=user, created_at__gte=since).count()
#         if recent_count >= 3:
#             raise serializers.ValidationError("Too many OTP requests. Try again after some time.")
#         self.context['user'] = user
#         return value

#     def create(self, validated_data):
#         user = self.context['user']
#         OTP.objects.filter(user=user, is_used=False).update(is_used=True)
#         code = generate_otp()
#         OTP.objects.create(user=user, code=code)

#         subject = "Your JobPortal OTP (Resent)"
#         message = f"Hello {user.first_name},\n\nYour new OTP is: {code}\nIt will expire in 10 minutes."
#         send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
#         return {"detail": "OTP resent."}

# class SigninSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)

#     def validate(self, data):
#         try:
#             user = User.objects.get(email=data['email'])
#         except User.DoesNotExist:
#             raise serializers.ValidationError("Invalid credentials.")

#         if not user.check_password(data['password']):
#             raise serializers.ValidationError("Invalid credentials.")

#         if not user.is_active:
#             raise serializers.ValidationError("Account not activated. Verify OTP first.")

#         data['user'] = user
#         return data


# from rest_framework import serializers
# from django.contrib.auth.models import User
# from .models import UserProfile, OTP
# from django.utils import timezone
# from datetime import timedelta
# import random
# from django.conf import settings
# from .utils import send_otp_email 
# from django.contrib.auth.hashers import check_password

# def generate_otp():
#     return f"{random.randint(0, 999999):06d}"

# class SignupSerializer(serializers.Serializer):
#     first_name = serializers.CharField()
#     last_name = serializers.CharField()
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)
#     confirm_password = serializers.CharField(write_only=True)
#     role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES)

#     def validate_email(self, value):
#         qs = User.objects.filter(email=value)
#         if qs.exists() and qs.first().is_active:
#             raise serializers.ValidationError("Email already registered. Please login.")
#         return value

#     def validate(self, data):
#         if data['password'] != data['confirm_password']:
#             raise serializers.ValidationError("Passwords do not match.")
#         return data

#     def create(self, validated_data):
#         email = validated_data['email']
#         user, created = User.objects.get_or_create(
#             email=email,
#             defaults={
#                 'username': email,
#                 'first_name': validated_data['first_name'],
#                 'last_name': validated_data['last_name'],
#                 'is_active': False
#             }
#         )
        
#         user.first_name = validated_data['first_name']
#         user.last_name = validated_data['last_name']
#         user.is_active = False
#         user.set_password(validated_data['password'])
#         user.save()

#         profile, _ = UserProfile.objects.get_or_create(
#             user=user, defaults={'role': validated_data['role']}
#         )
#         profile.role = validated_data['role']
#         profile.save()


#         OTP.objects.filter(user=user, is_used=False).update(is_used=True)

        
#         code = generate_otp()
#         OTP.objects.create(user=user, code=code)

    
#         try:
#             send_otp_email(email, code, user.first_name, subject="Your JobPortal OTP Code")
#         except Exception as e:
            
#             raise serializers.ValidationError(
#                 f"Could not send OTP email. Please check email settings. ({e})"
#             )

#         return user

# class VerifyOTPSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     otp = serializers.CharField()

#     def validate(self, data):
#         try:
#             user = User.objects.get(email=data['email'])
#         except User.DoesNotExist:
#             raise serializers.ValidationError("No user with this email. Please signup.")

#         otp_qs = OTP.objects.filter(user=user, is_used=False).order_by('-created_at')
#         if not otp_qs.exists():
#             raise serializers.ValidationError("No OTP found. Please request resend.")

#         otp_obj = otp_qs.first()
#         if otp_obj.is_expired():
#             raise serializers.ValidationError("OTP expired. Request a new one.")
#         if otp_obj.code != data['otp']:
#             raise serializers.ValidationError("Invalid OTP.")

#         data['user'] = user
#         data['otp_obj'] = otp_obj
#         return data

#     def save(self):
#         user = self.validated_data['user']
#         otp_obj = self.validated_data['otp_obj']
#         otp_obj.is_used = True
#         otp_obj.save()
#         user.is_active = True
#         user.save()
#         return user

# class ResendOTPSerializer(serializers.Serializer):
#     email = serializers.EmailField()

#     def validate_email(self, value):
#         try:
#             user = User.objects.get(email=value)
#         except User.DoesNotExist:
#             raise serializers.ValidationError("No account with this email. Please signup first.")
#         if user.is_active:
#             raise serializers.ValidationError("Account already active. Please login.")
#         since = timezone.now() - timedelta(minutes=30)
#         recent_count = OTP.objects.filter(user=user, created_at__gte=since).count()
#         if recent_count >= 3:
#             raise serializers.ValidationError("Too many OTP requests. Try again after some time.")
#         self.context['user'] = user
#         return value

#     def create(self, validated_data):
#         user = self.context['user']

        
#         OTP.objects.filter(user=user, is_used=False).update(is_used=True)

        
#         code = generate_otp()
#         OTP.objects.create(user=user, code=code)


#         try:
#             send_otp_email(user.email, code, user.first_name, subject="Your JobPortal OTP (Resent)")
#         except Exception as e:
#             raise serializers.ValidationError(
#                 f"Could not send OTP email. Please check email settings. ({e})"
#             )

#         return {"detail": "OTP resent."}

# class SigninSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)

#     def validate(self, data):
#         try:
#             user = User.objects.get(email=data['email'])
#         except User.DoesNotExist:
#             raise serializers.ValidationError("Invalid credentials.")

#         if not user.check_password(data['password']):
#             raise serializers.ValidationError("Invalid credentials.")

#         if not user.is_active:
#             raise serializers.ValidationError("Account not activated. Verify OTP first.")

#         data['user'] = user
#         return data



# class ChangePasswordSerializer(serializers.Serializer):
#     current_password = serializers.CharField(write_only=True)
#     new_password = serializers.CharField(write_only=True)
#     confirm_password = serializers.CharField(write_only=True)

#     def validate(self, data):
#         if data['new_password'] != data['confirm_password']:
#             raise serializers.ValidationError("New passwords do not match")
#         return data


# class ForgotPasswordSerializer(serializers.Serializer):
#     email = serializers.EmailField()


# class ResetPasswordSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     otp = serializers.CharField(write_only=True)
#     new_password = serializers.CharField(write_only=True)
#     confirm_password = serializers.CharField(write_only=True)

#     def validate(self, data):
#         if data['new_password'] != data['confirm_password']:
#             raise serializers.ValidationError("Passwords do not match")
#         return data




# accounts/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
import json
from companies import permissions
from .models import UserProfile, OTP
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from .utils import generate_otp, send_otp_email
from django.contrib.auth import get_user_model
from followunfollow.models import Follow

    
       
def _invalidate_old_otps(user):
    OTP.objects.filter(user=user, is_used=False).update(is_used=True)


class SignupSerializer(serializers.Serializer):
    full_name = serializers.CharField()  # changed from first_name
    last_name = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES)

    def validate_email(self, value):
        qs = User.objects.filter(email=value)
        if qs.exists() and qs.first().is_active:
            raise serializers.ValidationError("Email already registered. Please login.")
        return value

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match.")
        return data

    def create(self, validated_data):
        email = validated_data['email']

        # Optionally, split full_name into first_name and last_name for Django User model
        name_parts = validated_data['full_name'].split(" ")
        first_name = name_parts[0]
        last_name_from_full = " ".join(name_parts[1:]) if len(name_parts) > 1 else ""
        last_name = validated_data.get('last_name', last_name_from_full)

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': first_name,
                'last_name': last_name,
                'is_active': False
            }
        )
        # Update user fields
        user.first_name = first_name
        user.last_name = last_name
        user.is_active = False
        user.set_password(validated_data['password'])
        user.save()

        # Create/update user profile with role
        profile, _ = UserProfile.objects.get_or_create(
            user=user,
            defaults={'role': validated_data['role']}
        )
        profile.role = validated_data['role']
        profile.save()

        # Invalidate old OTPs and create new one
        _invalidate_old_otps(user)
        code = generate_otp()
        OTP.objects.create(user=user, code=code, purpose='signup')

        # Send email (order: to_email, code, first_name)
        try:
            send_otp_email(email, code, user.first_name, subject="Your JobPortal OTP Code")
        except Exception as e:
            raise serializers.ValidationError(
                f"Could not send OTP email. Check email settings. ({e})"
            )

        return user











User = get_user_model()


class MyprofileSerializer(serializers.Serializer):
    # User fields
    id = serializers.IntegerField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)

    # Profile simple fields
    role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES, required=False)
    phone = serializers.CharField(required=False, allow_blank=True)
    about = serializers.CharField(required=False, allow_blank=True)
    dob = serializers.DateField(required=False, allow_null=True)
    nationality = serializers.CharField(required=False, allow_blank=True)
    languages = serializers.ListField(child=serializers.CharField(), required=False, allow_empty=True)

    # Structured fields expected by frontend
    skills = serializers.ListField(child=serializers.CharField(), required=False)
    education = serializers.ListField(child=serializers.DictField(), required=False)
    experience = serializers.ListField(child=serializers.DictField(), required=False)
    projects = serializers.ListField(child=serializers.DictField(), required=False)

    # files & links
    photo = serializers.ImageField(required=False, allow_null=True)
    cover_photo = serializers.ImageField(required=False, allow_null=True)
    resume = serializers.FileField(required=False, allow_null=True)
    github_url = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    portfolio_url = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    linkedin_url = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def _parse_json_field(self, value):
        """Return Python list/dict from DB field (which may be JSON string or actual list)."""
        if not value:
            return []
        if isinstance(value, (list, dict)):
            return value
        if isinstance(value, str):
            try:
                return json.loads(value)
            except Exception:
                # Fallback: if it's comma-separated string, return list
                return [p.strip() for p in value.split(",") if p.strip()]
        return []

    def to_representation(self, instance):
        profile, _ = UserProfile.objects.get_or_create(user=instance)
        request = self.context.get("request")

        followers = Follow.objects.filter(following=instance, status="accepted")
        following = Follow.objects.filter(follower=instance, status="accepted")

        return {
            "id": instance.id,
            "email": instance.email,
            "first_name": instance.first_name,
            "last_name": instance.last_name,
            "role": profile.role,
            "phone": profile.phone,
            "about": profile.about,
            "dob": profile.dob,
            "nationality": profile.nationality,
            "languages": [lang.strip() for lang in profile.languages.split(",")] if profile.languages else [],
            "skills": self._parse_json_field(profile.skills),
            "education": self._parse_json_field(profile.education),
            "experience": self._parse_json_field(profile.experience),
            "projects": self._parse_json_field(profile.projects),
            "photo": request.build_absolute_uri(profile.photo.url) if (request and profile.photo) else None,
            "cover_photo": request.build_absolute_uri(profile.cover_photo.url) if (request and profile.cover_photo) else None,
            "resume": request.build_absolute_uri(profile.resume.url) if (request and profile.resume) else None,
            "github_url": profile.github_url or "",
            "portfolio_url": profile.portfolio_url or "",
            "linkedin_url": profile.linkedin_url or "",
            "followers_count": followers.count(),
            "following_count": following.count(),
        }

    def update(self, instance, validated_data):
        profile, _ = UserProfile.objects.get_or_create(user=instance)

        # update User fields
        for field in ("first_name", "last_name"):
            if field in validated_data:
                setattr(instance, field, validated_data[field])
        instance.save()

        # Update simple fields - convert languages list to comma-separated string
        simple_fields = ("role", "phone", "about", "dob", "nationality")
        for field in simple_fields:
            if field in validated_data:
                setattr(profile, field, validated_data[field])

        # Handle languages specially - convert array to comma-separated string
        if "languages" in validated_data:
            lang_value = validated_data["languages"]
            if isinstance(lang_value, list):
                profile.languages = ", ".join(lang_value)
            else:
                profile.languages = lang_value

        # Handle URL fields - set to empty string if blank
        for url_field in ("github_url", "portfolio_url", "linkedin_url"):
            if url_field in validated_data:
                url_value = validated_data[url_field]
                if url_value in (None, ""):
                    setattr(profile, url_field, "")
                else:
                    setattr(profile, url_field, url_value)

        # Convert structured fields into JSON strings for DB storage
        def _store_json(field):
            if field in validated_data:
                try:
                    setattr(profile, field, json.dumps(validated_data[field]))
                except Exception:
                    setattr(profile, field, json.dumps([]))

        for f in ("skills", "education", "experience", "projects"):
            _store_json(f)

        # photo
        if "photo" in validated_data:
            if validated_data["photo"] is None:
                if profile.photo:
                    profile.photo.delete(save=False)
                profile.photo = None
            else:
                profile.photo = validated_data["photo"]

        # cover_photo
        if "cover_photo" in validated_data:
            if validated_data["cover_photo"] is None:
                if profile.cover_photo:
                    profile.cover_photo.delete(save=False)
                profile.cover_photo = None
            else:
                profile.cover_photo = validated_data["cover_photo"]

        # resume
        if "resume" in validated_data:
            if validated_data["resume"] is None:
                if profile.resume:
                    profile.resume.delete(save=False)
                profile.resume = None
            else:
                profile.resume = validated_data["resume"]

        profile.save()
        return instance


class ResendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("No account with this email. Please signup first.")
        if user.is_active:
            raise serializers.ValidationError("Account already active. Please login.")
        since = timezone.now() - timedelta(minutes=30)
        recent_count = OTP.objects.filter(user=user, created_at__gte=since).count()
        if recent_count >= 3:
            raise serializers.ValidationError("Too many OTP requests. Try again after some time.")
        self.context['user'] = user
        return value

    def create(self, validated_data):
        user = self.context['user']
        _invalidate_old_otps(user)
        code = generate_otp()
        OTP.objects.create(user=user, code=code)
        try:
            send_otp_email(user.email, code, user.first_name, subject="Your JobPortal OTP (Resent)")
        except Exception as e:
            raise serializers.ValidationError(f"Could not send OTP email. ({e})")
        return {"detail": "OTP resent."}


class SigninSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid credentials.")

        if not user.check_password(data['password']):
            raise serializers.ValidationError("Invalid credentials.")

        if not user.is_active:
            raise serializers.ValidationError("Account not activated. Verify OTP first.")

        data['user'] = user
        return data


# Password-related serializers (change/forgot/reset)
class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("New passwords do not match")
        return data


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()






class VerifySignupOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(write_only=True)

    def validate(self, data):
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError("No user with this email. Please signup.")

        otp_qs = OTP.objects.filter(user=user, is_used=False, purpose='signup').order_by('-created_at')
        if not otp_qs.exists():
            raise serializers.ValidationError("No OTP found. Please request resend.")

        otp_obj = otp_qs.first()
        if otp_obj.is_expired():
            raise serializers.ValidationError("OTP expired. Request a new one.")
        if otp_obj.code != data['otp']:
            raise serializers.ValidationError("Invalid OTP.")

        data['user'] = user
        data['otp_obj'] = otp_obj
        return data

    def save(self):
        user = self.validated_data['user']
        otp_obj = self.validated_data['otp_obj']
        otp_obj.is_used = True
        otp_obj.save()
        user.is_active = True  # Activate account after signup OTP
        user.save()
        return user


class VerifyResetOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(write_only=True)

    def validate(self, data):
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError("No user with this email.")

        # Only check purpose='reset' and latest OTP
        otp_qs = OTP.objects.filter(user=user, purpose='reset').order_by('-created_at')
        if not otp_qs.exists():
            raise serializers.ValidationError("No OTP found. Please request a new one.")

        otp_obj = otp_qs.first()
        if otp_obj.is_expired():
            raise serializers.ValidationError("OTP expired. Request a new one.")
        if otp_obj.code != data['otp']:
            raise serializers.ValidationError("Invalid OTP.")

        data['user'] = user
        data['otp_obj'] = otp_obj
        return data

    def save(self):
        # Do NOT mark OTP as used here. It will be marked after password reset
        return self.validated_data['user']


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        return data
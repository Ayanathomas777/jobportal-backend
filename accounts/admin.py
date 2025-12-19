# admin.py
from datetime import timedelta

from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils import timezone
from django.utils.safestring import mark_safe

# from rest_framework.authtoken.models import Token

from .models import UserProfile, OTP
from .utils import generate_otp, send_otp_email

User = get_user_model()


# --- Show UserProfile inline on the User admin page ---
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = "profile"


class CustomUserAdmin(DjangoUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ("email", "first_name", "last_name", "is_active", "is_staff", "get_role")
    list_filter = ("is_staff", "is_superuser", "is_active", "userprofile__role")
    search_fields = ("email", "first_name", "last_name")
    ordering = ("email",)

    def get_role(self, obj):
        try:
            return obj.userprofile.role
        except UserProfile.DoesNotExist:
            return "-"
    get_role.short_description = "Role"


# unregister/register user admin safely
try:
    admin.site.unregister(User)
except Exception:
    pass
admin.site.register(User, CustomUserAdmin)


# --- UserProfile admin ---
# class UserProfileAdmin(admin.ModelAdmin):
#     list_display = ("get_email", "role")
#     search_fields = ("user__email", "user__first_name", "user__last_name")
#     list_filter = ("role",)

#     list_display = ("user", "role", "phone", "photo_thumb")
#     readonly_fields = ("photo_thumb",)
#     search_fields = ("user__email", "user__first_name", "user__last_name")
#     list_filter = ("role",)

#     def photo_thumb(self, obj):
#         if obj.photo:
#             return mark_safe(f'<img src="{obj.photo.url}" style="height:60px;border-radius:8px;" />')
#         return "-"
#     photo_thumb.short_description = "Photo"

#     def get_email(self, obj):
#         return obj.user.email
#     get_email.short_description = "User Email"


# admin.site.register(UserProfile, UserProfileAdmin)



class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "get_email", "role", "phone", "photo_thumb")
    search_fields = ("user__email", "user__first_name", "user__last_name")
    list_filter = ("role",)
    readonly_fields = ("photo_thumb",)

    def photo_thumb(self, obj):
        if obj.photo:
            return mark_safe(f'<img src="{obj.photo.url}" style="height:60px;border-radius:8px;" />')
        return "-"
    photo_thumb.short_description = "Photo"

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = "User Email"


# admin.site.register(UserProfile, UserProfileAdmin)



# --- OTP admin with helpful actions ---
class OTPAdmin(admin.ModelAdmin):
    list_display = ("id", "user_email", "code", "is_used", "created_at", "expires_at", "is_expired")
    readonly_fields = ("created_at",)
    search_fields = ("user__email", "code")
    list_filter = ("is_used", "created_at")
    actions = ("mark_as_used", "mark_as_unused", "resend_otp_for_users")

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = "User Email"

    def expires_at(self, obj):
        if getattr(obj, "created_at", None):
            return obj.created_at + timedelta(minutes=10)
        return "-"
    expires_at.short_description = "Expires At"

    def is_expired(self, obj):
        # Prefer model method if available
        if hasattr(obj, "is_expired"):
            try:
                return obj.is_expired()
            except Exception:
                return False
        # fallback: treat OTP older than 10 minutes as expired
        if getattr(obj, "created_at", None):
            return timezone.now() > obj.created_at + timedelta(minutes=10)
        return False
    is_expired.boolean = True
    is_expired.short_description = "Expired"

    def mark_as_used(self, request, queryset):
        updated = queryset.update(is_used=True)
        self.message_user(request, f"{updated} OTP(s) marked as used.", level=messages.SUCCESS)
    mark_as_used.short_description = "Mark selected OTPs as used"

    def mark_as_unused(self, request, queryset):
        updated = queryset.update(is_used=False)
        self.message_user(request, f"{updated} OTP(s) marked as unused.", level=messages.SUCCESS)
    mark_as_unused.short_description = "Mark selected OTPs as unused"

    def resend_otp_for_users(self, request, queryset):
        """
        For each selected OTP row this will:
        - invalidate any unused OTPs for that user
        - create a fresh OTP
        - send it via send_otp_email()
        (skips duplicate users in selection)
        """
        success = 0
        failures = []
        processed = set()

        for otp in queryset:
            user = getattr(otp, "user", None)
            if not user or user.email in processed:
                continue
            processed.add(user.email)

            # invalidate old unused OTPs
            OTP.objects.filter(user=user, is_used=False).update(is_used=True)
            # create new
            code = generate_otp()
            OTP.objects.create(user=user, code=code)
            # send
            try:
                send_otp_email(user.email, code, user.first_name, subject="Your OTP (admin resend)")
                success += 1
            except Exception as exc:
                failures.append((user.email, str(exc)))

        msg = f"Resent OTP to {success} user(s)."
        if failures:
            msg += " Failures: " + ", ".join(e[0] for e in failures)
            self.message_user(request, msg, level=messages.WARNING)
        else:
            self.message_user(request, msg, level=messages.SUCCESS)
    resend_otp_for_users.short_description = "Resend OTP for selected users (invalidate previous)"

admin.site.register(OTP, OTPAdmin)


# --- Token admin (optional but useful during dev) ---
class TokenAdmin(admin.ModelAdmin):
    list_display = ("key", "user_email", "created")
    search_fields = ("key", "user__email")

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = "User Email"


# admin.site.register(Token, TokenAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "photo_thumb")
    readonly_fields = ("photo_thumb",)
    search_fields = ("user__email", "user__first_name", "user__last_name")
    list_filter = ("role",)

    def photo_thumb(self, obj):
        if obj.photo:
            return mark_safe(f'<img src="{obj.photo.url}" style="height:60px;border-radius:8px;" />')
        return "-"
    photo_thumb.short_description = "Photo"
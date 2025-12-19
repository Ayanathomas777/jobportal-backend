# from django.urls import path
# from .views import SignupView, VerifyOTPView, ResendOTPView, SigninAPIView,ChangePasswordView,ForgotPasswordView,ResetPasswordView,MyprofileView,VerifyResetOTPView,VerifySignupOTPView
# from rest_framework_simplejwt.views import (
#     TokenObtainPairView,
#     TokenRefreshView,
# )




# urlpatterns = [
#     path('signup/', SignupView.as_view(), name='signup'),


#     path('verify-signup-otp/', VerifySignupOTPView.as_view(), name='verify-signup-otp'),
#     path('verify-reset-otp/', VerifyResetOTPView.as_view(), name='verify-reset-otp'),

#     path('resend-otp/', ResendOTPView.as_view(), name='resend-otp'),
#     path('signin/', SigninAPIView.as_view(), name='signin'),
#     path('change-password/', ChangePasswordView.as_view(), name='change-password'),
#     path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
#     path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
#     path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
#     path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
#     path('myprofile/',MyprofileView.as_view(),name='myprofile')
# ]



from django.urls import path
from .views import (
    SignupView,
    ResendOTPView,
    SigninAPIView,
    ChangePasswordView,
    ForgotPasswordView,
    ResetPasswordView,
    MyprofileView,
    VerifyResetOTPView,
    VerifySignupOTPView,
    my_profile
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),

    # ✅ Separate OTP verification endpoints
    path('verify-signup-otp/', VerifySignupOTPView.as_view(), name='verify-signup-otp'),
    path('verify-reset-otp/', VerifyResetOTPView.as_view(), name='verify-reset-otp'),

    path('resend-otp/', ResendOTPView.as_view(), name='resend-otp'),
    path('signin/', SigninAPIView.as_view(), name='signin'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),

    # JWT token endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('myprofile/', MyprofileView.as_view(), name='myprofile'),
    path('profiles/me/',my_profile,name='my_profile'),
]

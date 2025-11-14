"""
Authentication URLs
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.custom_login, name='login'),
    path('token/', views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('logout/', views.logout, name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('google/', views.google_auth, name='google_auth'),
    
    # Email verification and password reset
    path('verify-email/', views.verify_email, name='verify_email'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/', views.reset_password, name='reset_password'),
    
    # User profile
    path('profile/', views.profile, name='profile'),
    path('profile/details/', views.user_profile_detail, name='user_profile_detail'),
    path('change-password/', views.change_password, name='change_password'),
    
    # Addresses
    path('addresses/', views.addresses, name='addresses'),
    path('addresses/<str:address_id>/', views.address_detail, name='address_detail'),
]

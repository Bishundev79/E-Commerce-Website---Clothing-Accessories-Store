"""
Authentication views
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User, Address, UserProfile
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    AddressSerializer,
    UserProfileSerializer,
    PasswordChangeSerializer
)
import uuid
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings
import google.oauth2.id_token
import google.auth.transport.requests


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def custom_login(request):
    """Custom login view with email authentication"""
    serializer = UserLoginSerializer(data=request.data)
    
    if serializer.is_valid():
        return Response(serializer.validated_data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom login view with user data"""
    serializer_class = UserLoginSerializer


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """User registration endpoint"""
    serializer = UserRegistrationSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        
        # Auto-verify email in development mode
        if settings.DEBUG:
            user.is_verified = True
            user.save()
        else:
            # Generate email verification token
            user.email_verification_token = str(uuid.uuid4())
            user.save()
            
            # Send verification email (in production, use Celery for async)
            try:
                send_verification_email(user)
            except Exception as e:
                print(f"Failed to send verification email: {e}")
        
        # Generate JWT tokens for immediate login
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Registration successful' + ('!' if settings.DEBUG else '. Please check your email for verification.'),
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'user_type': user.user_type,
                'is_verified': user.is_verified,
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_email(request):
    """Email verification endpoint"""
    token = request.data.get('token')
    
    if not token:
        return Response(
            {'error': 'Verification token is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = User.objects(email_verification_token=token).first()
    
    if not user:
        return Response(
            {'error': 'Invalid verification token.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user.is_verified = True
    user.email_verification_token = None
    user.save()
    
    return Response(
        {'message': 'Email verified successfully.'},
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def forgot_password(request):
    """Forgot password endpoint"""
    email = request.data.get('email')
    
    if not email:
        return Response(
            {'error': 'Email is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = User.objects(email=email).first()
    
    if user:
        # Generate password reset token
        user.password_reset_token = str(uuid.uuid4())
        user.password_reset_expires = datetime.utcnow() + timedelta(hours=1)
        user.save()
        
        # Send password reset email
        try:
            send_password_reset_email(user)
        except Exception as e:
            print(f"Failed to send password reset email: {e}")
    
    # Always return success to prevent email enumeration
    return Response(
        {'message': 'If an account with this email exists, a password reset link has been sent.'},
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def reset_password(request):
    """Reset password endpoint"""
    token = request.data.get('token')
    new_password = request.data.get('new_password')
    
    if not token or not new_password:
        return Response(
            {'error': 'Token and new password are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = User.objects(
        password_reset_token=token,
        password_reset_expires__gte=datetime.utcnow()
    ).first()
    
    if not user:
        return Response(
            {'error': 'Invalid or expired reset token.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate password strength (basic validation)
    if len(new_password) < 8:
        return Response(
            {'error': 'Password must be at least 8 characters long.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user.set_password(new_password)
    user.password_reset_token = None
    user.password_reset_expires = None
    user.save()
    
    return Response(
        {'message': 'Password reset successfully.'},
        status=status.HTTP_200_OK
    )


@api_view(['GET', 'PUT'])
@permission_classes([permissions.IsAuthenticated])
def profile(request):
    """User profile endpoint"""
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    if not user:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def addresses(request):
    """User addresses endpoint"""
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    if not user:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'GET':
        user_addresses = Address.objects(user=user, is_active=True)
        serializer = AddressSerializer(user_addresses, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = AddressSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            address = serializer.save()
            
            # If this is set as default, unset other default addresses
            if address.is_default:
                Address.objects(user=user, is_default=True).update(is_default=False)
                address.is_default = True
                address.save()
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def address_detail(request, address_id):
    """Individual address endpoint"""
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    if not user:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    address = Address.objects(id=address_id, user=user, is_active=True).first()
    
    if not address:
        return Response(
            {'error': 'Address not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'GET':
        serializer = AddressSerializer(address)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = AddressSerializer(address, data=request.data, partial=True)
        if serializer.is_valid():
            updated_address = serializer.save()
            
            # Handle default address logic
            if updated_address.is_default:
                Address.objects(user=user, is_default=True).exclude(id=address_id).update(is_default=False)
            
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        address.is_active = False
        address.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'PUT'])
@permission_classes([permissions.IsAuthenticated])
def user_profile_detail(request):
    """User profile details endpoint"""
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    if not user:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    profile = UserProfile.objects(user=user).first()
    
    if not profile:
        profile = UserProfile(user=user)
        profile.save()
    
    if request.method == 'GET':
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """Change password endpoint"""
    serializer = PasswordChangeSerializer(data=request.data, context={'request': request})
    
    if serializer.is_valid():
        serializer.save()
        return Response(
            {'message': 'Password changed successfully.'},
            status=status.HTTP_200_OK
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout(request):
    """Logout endpoint"""
    try:
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        
        return Response(
            {'message': 'Logged out successfully.'},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {'error': 'Invalid token.'},
            status=status.HTTP_400_BAD_REQUEST
        )


# Helper functions
def send_verification_email(user):
    """Send email verification email"""
    subject = 'Verify Your Email - E-Commerce Platform'
    message = f'''
    Hi {user.first_name},
    
    Please click the link below to verify your email address:
    http://localhost:3000/verify-email?token={user.email_verification_token}
    
    If you didn't create an account, please ignore this email.
    
    Best regards,
    E-Commerce Platform Team
    '''
    
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False,
    )


def send_password_reset_email(user):
    """Send password reset email"""
    subject = 'Reset Your Password - E-Commerce Platform'
    message = f'''
    Hi {user.first_name},
    
    You requested a password reset. Click the link below to reset your password:
    http://localhost:3000/reset-password?token={user.password_reset_token}
    
    This link will expire in 1 hour.
    
    If you didn't request this, please ignore this email.
    
    Best regards,
    E-Commerce Platform Team
    '''
    
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False,
    )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def google_auth(request):
    """Google OAuth authentication endpoint"""
    token = request.data.get('token')
    
    if not token:
        return Response(
            {'error': 'Google token is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Verify Google token
        # Replace with your actual Google Client ID
        GOOGLE_CLIENT_ID = "1030261447012-srdkotajjbhmn14oje9tgejr7gmoic10.apps.googleusercontent.com"
        
        idinfo = google.oauth2.id_token.verify_oauth2_token(
            token, 
            google.auth.transport.requests.Request(),
            GOOGLE_CLIENT_ID
        )
        
        email = idinfo['email']
        first_name = idinfo.get('given_name', '')
        last_name = idinfo.get('family_name', '')
        
        # Get or create user
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'username': email,
                'is_verified': True,  # Google users are pre-verified
            }
        )
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Authentication successful',
            'user': {
                'id': str(user.id),
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'user_type': user.user_type,
                'is_verified': user.is_verified,
            },
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }
        })
        
    except ValueError as e:
        return Response(
            {'error': 'Invalid Google token'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': f'Authentication failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

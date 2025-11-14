"""
Authentication serializers
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User, Address, UserProfile
import re
from datetime import datetime


class UserRegistrationSerializer(serializers.Serializer):
    """User registration serializer"""
    
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    password_confirm = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=30)
    last_name = serializers.CharField(max_length=30)
    phone_number = serializers.CharField(max_length=15, required=False)
    
    def validate_email(self, value):
        """Validate email uniqueness"""
        if User.objects(email=value).first():
            raise serializers.ValidationError("User with this email already exists.")
        return value
    
    def validate_password(self, value):
        """Validate password strength"""
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        
        if not re.search(r'[A-Z]', value):
            raise serializers.ValidationError("Password must contain at least one uppercase letter.")
        
        if not re.search(r'[a-z]', value):
            raise serializers.ValidationError("Password must contain at least one lowercase letter.")
        
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Password must contain at least one digit.")
        
        return value
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs
    
    def create(self, validated_data):
        """Create new user"""
        validated_data.pop('password_confirm')
        user = User(**validated_data)
        user.set_password(validated_data['password'])
        user.save()
        
        # Create user profile
        UserProfile(user=user).save()
        
        return user


class UserLoginSerializer(serializers.Serializer):
    """Custom login serializer with JWT tokens and user data"""
    
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """Validate credentials and return tokens with user data"""
        email = attrs.get('email')
        password = attrs.get('password')
        
        # Get user from email
        user = User.objects(email=email).first()
        if not user:
            raise serializers.ValidationError("Invalid credentials.")
        
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials.")
        
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")
        
        # Generate JWT tokens
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)
        
        # Update last login
        user.last_login = datetime.utcnow()
        user.save()
        
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'user_type': user.user_type,
                'is_verified': user.is_verified,
            }
        }


class UserSerializer(serializers.Serializer):
    """User serializer for profile data"""
    
    id = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField(max_length=30)
    last_name = serializers.CharField(max_length=30)
    phone_number = serializers.CharField(max_length=15, required=False)
    date_of_birth = serializers.DateTimeField(required=False)
    user_type = serializers.CharField(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    date_joined = serializers.DateTimeField(read_only=True)
    
    def update(self, instance, validated_data):
        """Update user instance"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class AddressSerializer(serializers.Serializer):
    """Address serializer"""
    
    id = serializers.CharField(read_only=True)
    address_type = serializers.ChoiceField(choices=Address.ADDRESS_TYPE_CHOICES)
    street_address = serializers.CharField(max_length=255)
    apartment = serializers.CharField(max_length=100, required=False)
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=20)
    country = serializers.CharField(max_length=100, default='India')
    is_default = serializers.BooleanField(default=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        """Create new address"""
        user = self.context['request'].user
        address = Address(user=user, **validated_data)
        address.save()
        return address
    
    def update(self, instance, validated_data):
        """Update address instance"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class UserProfileSerializer(serializers.Serializer):
    """User profile serializer"""
    
    id = serializers.CharField(read_only=True)
    avatar = serializers.URLField(required=False)
    gender = serializers.ChoiceField(choices=UserProfile.GENDER_CHOICES, required=False)
    bio = serializers.CharField(max_length=500, required=False)
    newsletter_subscription = serializers.BooleanField(default=True)
    sms_notifications = serializers.BooleanField(default=False)
    email_notifications = serializers.BooleanField(default=True)
    preferred_categories = serializers.ListField(
        child=serializers.CharField(), required=False
    )
    preferred_brands = serializers.ListField(
        child=serializers.CharField(), required=False
    )
    size_preferences = serializers.CharField(required=False)
    facebook_url = serializers.URLField(required=False)
    instagram_url = serializers.URLField(required=False)
    twitter_url = serializers.URLField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def update(self, instance, validated_data):
        """Update profile instance"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PasswordChangeSerializer(serializers.Serializer):
    """Password change serializer"""
    
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(min_length=8, write_only=True)
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate_old_password(self, value):
        """Validate old password"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value
    
    def validate_new_password(self, value):
        """Validate new password strength"""
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        
        if not re.search(r'[A-Z]', value):
            raise serializers.ValidationError("Password must contain at least one uppercase letter.")
        
        if not re.search(r'[a-z]', value):
            raise serializers.ValidationError("Password must contain at least one lowercase letter.")
        
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Password must contain at least one digit.")
        
        return value
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords do not match.")
        return attrs
    
    def save(self):
        """Change user password"""
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user

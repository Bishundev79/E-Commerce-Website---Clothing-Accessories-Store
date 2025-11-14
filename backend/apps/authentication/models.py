"""
Authentication models using MongoEngine
"""
from mongoengine import Document, StringField, EmailField, BooleanField, DateTimeField, ListField, ReferenceField, IntField
from django.contrib.auth.hashers import make_password, check_password
from datetime import datetime
import uuid


class User(Document):
    """Custom User model using MongoEngine"""
    
    # User Types
    USER_TYPE_CHOICES = (
        ('customer', 'Customer'),
        ('admin', 'Admin'),
        ('staff', 'Staff'),
    )
    
    # Basic Information
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    email = EmailField(required=True, unique=True)
    password = StringField(required=True, max_length=128)
    first_name = StringField(max_length=30)
    last_name = StringField(max_length=30)
    
    # User Status
    is_active = BooleanField(default=True)
    is_verified = BooleanField(default=False)
    user_type = StringField(choices=USER_TYPE_CHOICES, default='customer')
    
    # Timestamps
    date_joined = DateTimeField(default=datetime.utcnow)
    last_login = DateTimeField()
    
    # Profile Information
    phone_number = StringField(max_length=15)
    date_of_birth = DateTimeField()
    
    # Verification
    email_verification_token = StringField()
    password_reset_token = StringField()
    password_reset_expires = DateTimeField()
    
    meta = {
        'collection': 'users',
        'indexes': ['email', 'user_type', 'is_active']
    }
    
    def set_password(self, raw_password):
        """Hash and set password"""
        self.password = make_password(raw_password)
    
    def check_password(self, raw_password):
        """Check if provided password matches"""
        return check_password(raw_password, self.password)
    
    def get_full_name(self):
        """Return full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def is_admin(self):
        """Check if user is admin"""
        return self.user_type == 'admin'
    
    def is_staff_member(self):
        """Check if user is staff"""
        return self.user_type in ['admin', 'staff']
    
    def __str__(self):
        return self.email


class Address(Document):
    """User address model"""
    
    ADDRESS_TYPE_CHOICES = (
        ('home', 'Home'),
        ('work', 'Work'),
        ('other', 'Other'),
    )
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user = ReferenceField(User, required=True)
    
    # Address Details
    address_type = StringField(choices=ADDRESS_TYPE_CHOICES, default='home')
    street_address = StringField(required=True, max_length=255)
    apartment = StringField(max_length=100)
    city = StringField(required=True, max_length=100)
    state = StringField(required=True, max_length=100)
    postal_code = StringField(required=True, max_length=20)
    country = StringField(required=True, max_length=100, default='India')
    
    # Status
    is_default = BooleanField(default=False)
    is_active = BooleanField(default=True)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'addresses',
        'indexes': ['user', 'is_default', 'is_active']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def get_full_address(self):
        """Return formatted full address"""
        address_parts = [
            self.street_address,
            self.apartment,
            self.city,
            self.state,
            self.postal_code,
            self.country
        ]
        return ', '.join(filter(None, address_parts))
    
    def __str__(self):
        return f"{self.address_type.title()} - {self.get_full_address()}"


class UserProfile(Document):
    """Extended user profile information"""
    
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer not to say'),
    )
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user = ReferenceField(User, required=True, unique=True)
    
    # Profile Information
    avatar = StringField()  # URL to profile image
    gender = StringField(choices=GENDER_CHOICES)
    bio = StringField(max_length=500)
    
    # Preferences
    newsletter_subscription = BooleanField(default=True)
    sms_notifications = BooleanField(default=False)
    email_notifications = BooleanField(default=True)
    
    # Shopping Preferences
    preferred_categories = ListField(StringField())
    preferred_brands = ListField(StringField())
    size_preferences = StringField()  # JSON string for size preferences
    
    # Social Media
    facebook_url = StringField()
    instagram_url = StringField()
    twitter_url = StringField()
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'user_profiles',
        'indexes': ['user']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Profile for {self.user.email}"

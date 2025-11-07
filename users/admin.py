from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DefaultUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile

# 1. Define the Inline Admin for UserProfile
class UserProfileInline(admin.StackedInline):
    """
    Allows UserProfile data to be edited on the same page as the User.
    """
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    # Use 'currency_preference' which is the custom field in UserProfile
    fields = ('currency_preference',)

# 2. Extend the Default User Admin
class CustomUserAdmin(DefaultUserAdmin):
    """
    Custom User Admin that includes the UserProfile inline.
    """
    inlines = (UserProfileInline,)
    
    # Optional: Add email to the list display for better overview
    list_display = DefaultUserAdmin.list_display + ('email',) 
    
    # Add 'Email address' to the fieldsets for non-superusers 
    # (it is often hidden by default in Django's UserAdmin)
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )


# 3. Unregister and Re-register
# Unregister the default User admin
admin.site.unregister(User) 

# Re-register the User model using the custom admin class
admin.site.register(User, CustomUserAdmin) 

# Note: Since UserProfile is handled as an inline, it does not need 
# to be registered separately unless you want a dedicated list view for profiles.
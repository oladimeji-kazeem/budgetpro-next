from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# To store additional, non-authentication related data about a user,
# we create a Profile model linked to the built-in User model using a OneToOneField.
class UserProfile(models.Model):
    """
    Stores supplementary, budget-specific information for a user.
    Linked 1-to-1 with the built-in Django User model.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Example field for future use: You can add budget-related preferences here
    currency_preference = models.CharField(
        max_length=5, 
        default='USD', 
        blank=True,
        help_text='The primary currency the user works with.'
    )

    def __str__(self):
        return f'{self.user.username} Profile'

# ==========================================================
# SIGNAL HANDLERS: Automatically create a UserProfile 
# when a new User is registered.
# ==========================================================

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Creates or updates the UserProfile when a User object is saved.
    """
    if created:
        UserProfile.objects.create(user=instance)
    else:
        # Ensure the profile is saved if it somehow wasn't created before.
        instance.userprofile.save()
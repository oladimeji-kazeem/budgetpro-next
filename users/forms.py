from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import User

# Custom registration form to ensure email is collected
class UserRegisterForm(UserCreationForm):
    # Add email field to the standard registration form
    email = forms.EmailField(required=True) 

    class Meta(UserCreationForm.Meta):
        # Use the default Django User model
        model = User
        # Include username, email, and the default password fields
        fields = ('username', 'email')
        
        # Override the field order if necessary
        # field_order = ('username', 'email')
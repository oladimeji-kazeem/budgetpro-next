from django.contrib import admin
from django.urls import path, include
from . import views # Import views from the main project to handle the homepage

urlpatterns = [
    # Django Admin site
    path('admin/', admin.site.urls),
    
    # Include the user authentication URLs (login, logout, password reset, etc.)
    # Note: These URLs will look for templates inside users/templates/registration/
    path('accounts/', include('django.contrib.auth.urls')),
    
    # Custom 'users' app URLs (registration) are now under a separate path to avoid conflicts
    path('auth/', include('users.urls')),

    # Homepage/Dashboard URL
    path('', views.home_view, name='home'),
]
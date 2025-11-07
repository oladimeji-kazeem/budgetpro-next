from django.urls import path
from . import views

# Define the namespace for this app's URLs
app_name = 'users'

urlpatterns = [
    # Custom registration view
    path('register/', views.register_view, name='register'),
]

# The remaining authentication URLs (login, logout, etc.) are handled by
# path('accounts/', include('django.contrib.auth.urls')),
# in the main budget_pro/urls.py file.
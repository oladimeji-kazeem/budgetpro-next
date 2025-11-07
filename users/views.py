from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import UserRegisterForm

def register_view(request):
    """
    Handles user registration using a custom form.
    """
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            # Use Django's messaging framework to provide feedback
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login') 
    else:
        form = UserRegisterForm()
        
    context = {
        'form': form,
        'title': 'Register'
    }
    return render(request, 'users/register.html', context)
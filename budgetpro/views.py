from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# Note: This view will be the default landing page after a successful login.
@login_required
def home_view(request):
    """
    Renders the main dashboard for BudgetPro.
    Requires the user to be logged in.
    """
    context = {
        'title': 'BudgetPro Dashboard',
        'username': request.user.username,
    }
    return render(request, 'home.html', context)
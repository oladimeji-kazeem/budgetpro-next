from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from django.db.models import Q # For selecting an approver
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
# Import JsonResponse for the new AJAX endpoint
from django.http import JsonResponse 

from .models import EmployeeRequest, Department, Location, State, Region
# Import all forms, including the new setup forms
from .forms import EmployeeRegistrationForm, ApprovalForm, StateForm, RegionForm, DepartmentForm, LocationForm

# Helper function to send the email
def send_request_email(request_instance, template_name, subject, recipient_email, context_data=None):
    """Renders an email template and sends the mail."""
    # Use context processor for request in template
    context = {'request_obj': request_instance, 'domain': '127.0.0.1:8000', **(context_data or {})}
    message = render_to_string(template_name, context)
    
    send_mail(
        subject,
        message,
        'no-reply@budgetpro.com', # Uses DEFAULT_FROM_EMAIL from settings
        [recipient_email],
        fail_silently=False,
    )

def employee_register_view(request):
    """
    Handles employee registration and fires the initial approval request email.
    Also determines and passes the designated approver to the template.
    """
    # 1. Determine Approver (Placeholder Logic) - Move this up to always provide context
    try:
        # In a real system, you'd use org charts. Here, we select the first superuser.
        designated_approver = User.objects.filter(is_superuser=True).order_by('id').first()
        if not designated_approver:
             # Fallback if no superuser exists
             designated_approver = User.objects.all().order_by('id').first()
             if not designated_approver:
                 raise User.DoesNotExist("No user found to act as approver.")
    except User.DoesNotExist as e:
        messages.error(request, f"System error: {e}")
        # Use a dummy context for error handling
        return render(request, 'access/employee_register.html', {'form': EmployeeRegistrationForm(), 'title': 'Employee Registration', 'designated_approver': None})
            
    if request.method == 'POST':
        form = EmployeeRegistrationForm(request.POST)
        if form.is_valid():
            
            # 2. Save the Request
            new_request = form.save(commit=False)
            new_request.approver = designated_approver # Use the determined approver
            new_request.save()
            
            # 3. Fire Approval Email to Approver
            send_request_email(
                new_request,
                'access/emails/approval_request.html',
                f'ACTION REQUIRED: New Employee Access Request for {new_request.first_name}',
                designated_approver.email,
                {'approver_name': designated_approver.username}
            )

            messages.success(request, 'Registration successfully submitted for approval. You will be notified via email of the outcome.')
            return redirect('home')
    else:
        form = EmployeeRegistrationForm()
        
    context = {
        'form': form,
        'title': 'Employee Registration',
        'designated_approver': designated_approver # Pass the approver to the GET context
    }
    return render(request, 'access/employee_register.html', context)

# NEW AJAX VIEW
def ajax_load_locations(request):
    """
    Returns a JSON response of locations filtered by the selected state_id.
    This is used by the JavaScript in employee_register.html.
    """
    # Use request.GET to get the state ID from the AJAX call
    state_id = request.GET.get('state_id') 
    
    # Filter locations based on the state's primary key
    locations = Location.objects.filter(state__pk=state_id).order_by('location_name')
    
    # Prepare data for JSON response
    location_data = [
        {'id': location.location_id, 'name': location.location_name} 
        for location in locations
    ]
    
    return JsonResponse({'locations': location_data})


def request_approval_view(request, request_id, action):
    """
    Handles the action link clicked in the approval email (tokenized URL).
    """
    # 1. Retrieve the request object securely using the UUID
    request_obj = get_object_or_404(EmployeeRequest, request_id=request_id)
    
    # Ensure request is still pending
    if request_obj.status != 'PENDING':
        messages.warning(request, f"This request has already been reviewed (Status: {request_obj.status}).")
        return render(request, 'access/request_action.html', {'request_obj': request_obj, 'reviewed': True})

    # 2. Handle POST (Approval/Decline submission)
    if request.method == 'POST':
        form = ApprovalForm(request.POST)
        
        if 'approve' in request.POST: # Approved
            request_obj.status = 'APPROVED'
            request_obj.decline_reason = None
            
            # Send Success Email to Requester
            send_request_email(
                request_obj,
                'access/emails/approval_update.html',
                'BudgetPro Access Request Approved!',
                request_obj.office_email
            )
            messages.success(request, "Request Approved! Confirmation email sent to the employee.")
            
        elif 'decline' in request.POST and form.is_valid(): # Declined
            request_obj.status = 'DECLINED'
            request_obj.decline_reason = form.cleaned_data.get('decline_reason') or 'No reason provided.'
            
            # Send Decline Email to Requester
            send_request_email(
                request_obj,
                'access/emails/decline_update.html',
                'BudgetPro Access Request Declined',
                request_obj.office_email,
                {'decline_reason': request_obj.decline_reason}
            )
            messages.warning(request, "Request Declined. Decline email sent to the employee with the reason.")
            
        request_obj.date_reviewed = timezone.now()
        request_obj.save()
        return render(request, 'access/request_action.html', {'request_obj': request_obj, 'reviewed': True})


    # 3. Handle GET (Show Approval/Decline Form)
    context = {
        'request_obj': request_obj,
        'form': ApprovalForm(),
        'action': action,
        'title': 'Review Access Request'
    }
    return render(request, 'access/request_action.html', context)

# ==========================================================
# CRUD Views for Setup Management Tables (State, Region, Dept, Location)
# All views require login
# ==========================================================

# --- STATE CRUD VIEWS ---

class StateListView(LoginRequiredMixin, ListView):
    model = State
    template_name = 'access/state_list.html'
    context_object_name = 'states'

class StateCreateView(LoginRequiredMixin, CreateView):
    model = State
    form_class = StateForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:state_list')

class StateUpdateView(LoginRequiredMixin, UpdateView):
    model = State
    form_class = StateForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:state_list')

class StateDeleteView(LoginRequiredMixin, DeleteView):
    model = State
    template_name = 'access/model_confirm_delete.html'
    success_url = reverse_lazy('access:state_list')

# --- REGION CRUD VIEWS ---

class RegionListView(LoginRequiredMixin, ListView):
    model = Region
    template_name = 'access/region_list.html'
    context_object_name = 'regions'

class RegionCreateView(LoginRequiredMixin, CreateView):
    model = Region
    form_class = RegionForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:region_list')

class RegionUpdateView(LoginRequiredMixin, UpdateView):
    model = Region
    form_class = RegionForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:region_list')

class RegionDeleteView(LoginRequiredMixin, DeleteView):
    model = Region
    template_name = 'access/model_confirm_delete.html'
    success_url = reverse_lazy('access:region_list')

# --- DEPARTMENT CRUD VIEWS ---

class DepartmentListView(LoginRequiredMixin, ListView):
    model = Department
    template_name = 'access/department_list.html'
    context_object_name = 'departments'

class DepartmentCreateView(LoginRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:department_list')

class DepartmentUpdateView(LoginRequiredMixin, UpdateView):
    model = Department
    form_class = DepartmentForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:department_list')

class DepartmentDeleteView(LoginRequiredMixin, DeleteView):
    model = Department
    template_name = 'access/model_confirm_delete.html'
    success_url = reverse_lazy('access:department_list')

# --- LOCATION CRUD VIEWS ---

class LocationListView(LoginRequiredMixin, ListView):
    model = Location
    template_name = 'access/location_list.html'
    context_object_name = 'locations'

class LocationCreateView(LoginRequiredMixin, CreateView):
    model = Location
    form_class = LocationForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:location_list')

class LocationUpdateView(LoginRequiredMixin, UpdateView):
    model = Location
    form_class = LocationForm # Using the new dedicated form
    template_name = 'access/model_form.html'
    success_url = reverse_lazy('access:location_list')

class LocationDeleteView(LoginRequiredMixin, DeleteView):
    model = Location
    template_name = 'access/model_confirm_delete.html'
    success_url = reverse_lazy('access:location_list')
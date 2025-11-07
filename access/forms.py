from django import forms
# Import all models that need a form
from .models import EmployeeRequest, Department, Location, State, Region 

# ==========================================================
# 1. Employee Registration Forms (Existing)
# ==========================================================

class EmployeeRegistrationForm(forms.ModelForm):
    """
    Form for new employee registration, used to create an EmployeeRequest instance.
    """
    # Add the State field for filtering the Location choices
    state = forms.ModelChoiceField(
        queryset=State.objects.all().order_by('state_name'),
        required=True,
        label='State (for filtering)',
        # Ensure the ID matches the ID expected by the JavaScript in the template
        widget=forms.Select(attrs={'class': 'form-input', 'id': 'id_state'}) 
    )

    class Meta:
        model = EmployeeRequest
        fields = [
            'first_name', 'last_name', 'office_email', 
            'phone_number', 'department', 'location'
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'form-input'}),
            'location': forms.Select(attrs={'class': 'form-input', 'id': 'id_location'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'office_email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Office Email'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Phone Number (Optional)'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure 'department' uses the custom 'form-input' style
        self.fields['department'].widget.attrs['class'] = 'form-input'

        # Initial setup for Location field
        # If the form is not bound (GET request), the Location field should be empty.
        if not self.is_bound:
            self.fields['location'].queryset = Location.objects.none()
        # If bound (POST request), filter the locations based on the submitted state for validation.
        elif self.data.get('state'):
            try:
                state_id = self.data.get('state')
                self.fields['location'].queryset = Location.objects.filter(state__pk=state_id).order_by('location_name')
            except (ValueError, TypeError):
                # Fallback in case of bad data
                self.fields['location'].queryset = Location.objects.none()

class ApprovalForm(forms.Form):
    """
    Simple form for the approver to optionally provide a decline reason.
    """
    decline_reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Reason for declining the request...', 
            'rows': 4,
            'class': 'form-input'
        }),
        required=False,
        label='Reason for Decline'
    )

# ==========================================================
# 2. Setup Management Forms (New CRUD Forms)
# ==========================================================

class StateForm(forms.ModelForm):
    class Meta:
        model = State
        fields = ['state_name']
        widgets = {
            'state_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g., California'}),
        }

class RegionForm(forms.ModelForm):
    class Meta:
        model = Region
        fields = ['region_name', 'states']
        widgets = {
            'region_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g., West Coast'}),
            # Note: Django's default SelectMultiple widget uses the 'form-input' class via base.html CSS
        }
        
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['dept_name']
        widgets = {
            'dept_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g., Sales, Finance'}),
        }

class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['location_name', 'state']
        widgets = {
            'location_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g., San Francisco Office'}),
            'state': forms.Select(attrs={'class': 'form-input'}),
        }
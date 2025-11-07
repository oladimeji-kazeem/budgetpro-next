from django import forms
from .models import EmployeeRequest, Department, Location

class EmployeeRegistrationForm(forms.ModelForm):
    """
    Form for new employee registration, used to create an EmployeeRequest instance.
    """
    class Meta:
        model = EmployeeRequest
        fields = [
            'first_name', 'last_name', 'office_email', 
            'phone_number', 'department', 'location'
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'form-input'}),
            'location': forms.Select(attrs={'class': 'form-input'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'office_email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Office Email'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Phone Number (Optional)'}),
        }
    
    # Ensure dropdowns use the custom 'form-input' style
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ['department', 'location']:
            self.fields[field_name].widget.attrs['class'] = 'form-input'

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
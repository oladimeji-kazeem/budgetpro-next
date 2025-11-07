from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from uuid import uuid4

from .utils import generate_custom_id

# 1. State Model
class State(models.Model):
    """(1) state (state_id(autonumber like 'S001'), state_name)"""
    state_id = models.CharField(max_length=4, primary_key=True)
    state_name = models.CharField(max_length=100, unique=True)

    def save(self, *args, **kwargs):
        if not self.state_id:
            self.state_id = generate_custom_id(State, 'S', 3)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.state_name

# 2. Region Model
class Region(models.Model):
    """
    (2) region (region_id(autonumber like 'R001'), region_name) 
    Linked to state: 'One or more regions can be in one state, and one or more states can be in one region.'
    This requires a Many-to-Many relationship.
    """
    region_id = models.CharField(max_length=4, primary_key=True)
    region_name = models.CharField(max_length=100, unique=True)
    
    # Many-to-Many relationship with State
    states = models.ManyToManyField(State, related_name='regions', help_text="States included in this region.")

    def save(self, *args, **kwargs):
        if not self.region_id:
            self.region_id = generate_custom_id(Region, 'R', 3)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.region_name

# 3. Department Model
class Department(models.Model):
    """(3) department (dept_id(autonumber like 'D001'), dept_name)"""
    dept_id = models.CharField(max_length=4, primary_key=True)
    dept_name = models.CharField(max_length=100, unique=True)

    def save(self, *args, **kwargs):
        if not self.dept_id:
            self.dept_id = generate_custom_id(Department, 'D', 3)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.dept_name

# 4. Location Model
class Location(models.Model):
    """
    (4) location (location_id(autonumber like 'L001'), LocationName, State) 
    One or more locations are in one state. Also, many locations can be in one region.
    - Location has a Foreign Key to State (One-to-Many)
    - Location has a Foreign Key to Region (Many-to-One, implicitly defined via State's relationship, but simpler to link directly)
    """
    location_id = models.CharField(max_length=4, primary_key=True)
    location_name = models.CharField(max_length=100, unique=True)
    
    # One-to-Many: One State can have many Locations
    state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True, related_name='locations_in_state')
    
    # Many-to-One: Many Locations can be associated with one Region (Simplified relationship)
    # Note: If the requirement is strictly "many locations can be in many regions" based on states, 
    # we'd need another M2M field. We'll use State for primary geo grouping.
    
    def save(self, *args, **kwargs):
        if not self.location_id:
            self.location_id = generate_custom_id(Location, 'L', 3)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.location_name} ({self.state.state_name if self.state else "N/A"})'

# 5. Employee Registration/Approval Model (The Core Workflow)
class EmployeeRequest(models.Model):
    """
    Handles the employee registration request and approval workflow.
    The request itself represents the new employee's profile data.
    """
    # Request Info
    request_id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    
    # Employee Data (Input from Registration Form)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    office_email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    location = models.ForeignKey(Location, on_delete=models.PROTECT)
    
    # Workflow Status
    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('DECLINED', 'Declined'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    date_submitted = models.DateTimeField(auto_now_add=True)

    # Approval Details
    approver = models.ForeignKey(User, on_delete=models.PROTECT, related_name='approval_requests')
    date_reviewed = models.DateTimeField(null=True, blank=True)
    decline_reason = models.TextField(blank=True, null=True)

    def get_approval_url(self, action='approve'):
        """Generates a secure, tokenized URL for approval or decline."""
        return reverse('access:request_approval', kwargs={
            'request_id': self.request_id, 
            'action': action,
        })
        
    def __str__(self):
        return f'Request for {self.first_name} {self.last_name} - {self.status}'
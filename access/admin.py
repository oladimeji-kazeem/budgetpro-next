from django.contrib import admin
from .models import State, Region, Department, Location, EmployeeRequest

# --- Custom Admin Classes for Setup Tables ---

@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('state_id', 'state_name')
    search_fields = ('state_name',)
    # Prevent manual modification of the auto-generated ID
    readonly_fields = ('state_id',) 

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('region_id', 'region_name', 'get_states_display')
    search_fields = ('region_name',)
    readonly_fields = ('region_id',)
    filter_horizontal = ('states',) # Better interface for Many-to-Many field

    def get_states_display(self, obj):
        return ", ".join([state.state_name for state in obj.states.all()])
    get_states_display.short_description = 'States Included'

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('dept_id', 'dept_name')
    search_fields = ('dept_name',)
    readonly_fields = ('dept_id',)

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('location_id', 'location_name', 'state')
    search_fields = ('location_name',)
    list_filter = ('state',)
    readonly_fields = ('location_id',)

# --- Employee Request Admin ---

@admin.register(EmployeeRequest)
class EmployeeRequestAdmin(admin.ModelAdmin):
    list_display = (
        'first_name', 'last_name', 'office_email', 'department', 
        'location', 'status', 'approver', 'date_submitted',
    )
    list_filter = ('status', 'department', 'location', 'date_submitted')
    search_fields = ('first_name', 'last_name', 'office_email')
    readonly_fields = (
        'request_id', 'date_submitted', 'date_reviewed', 
        'first_name', 'last_name', 'office_email', 'phone_number', 
        'department', 'location' # Prevent editing core request data after submission
    )
    actions = ['mark_approved', 'mark_declined']
    
    # Custom Admin Action to approve selected requests
    @admin.action(description='Mark selected requests as Approved')
    def mark_approved(self, request, queryset):
        # We should not simply set the status in a production app, 
        # but this mimics bulk approval for testing.
        queryset.filter(status='PENDING').update(status='APPROVED', date_reviewed=timezone.now())
        self.message_user(request, f"{queryset.count()} requests marked as approved.")
        
    # Custom Admin Action to decline selected requests
    @admin.action(description='Mark selected requests as Declined')
    def mark_declined(self, request, queryset):
        queryset.filter(status='PENDING').update(status='DECLINED', date_reviewed=timezone.now(), decline_reason="Declined via Admin Bulk Action.")
        self.message_user(request, f"{queryset.count()} requests marked as declined.")
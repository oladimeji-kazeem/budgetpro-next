from django.urls import path
from . import views
from .views import (
    StateListView, StateCreateView, StateUpdateView, StateDeleteView,
    RegionListView, RegionCreateView, RegionUpdateView, RegionDeleteView,
    DepartmentListView, DepartmentCreateView, DepartmentUpdateView, DepartmentDeleteView,
    LocationListView, LocationCreateView, LocationUpdateView, LocationDeleteView,
)

app_name = 'access'

urlpatterns = [
    # --- Employee Registration/Approval Workflow ---
    path('employee/register/', views.employee_register_view, name='employee_register'),
    path('request/<uuid:request_id>/<str:action>/', views.request_approval_view, name='request_approval'),

    # --- AJAX Endpoint for Dynamic Dropdowns ---
    path('ajax/load-locations/', views.ajax_load_locations, name='ajax_load_locations'),

    # --- SETUP MANAGEMENT (CRUD) ---
    path('setup/', StateListView.as_view(), name='setup_management_index'), # Index page (defaulting to State list)

    # State CRUD
    path('states/', StateListView.as_view(), name='state_list'),
    path('states/add/', StateCreateView.as_view(), name='state_create'),
    path('states/<str:pk>/edit/', StateUpdateView.as_view(), name='state_update'),
    path('states/<str:pk>/delete/', StateDeleteView.as_view(), name='state_delete'),

    # Region CRUD
    path('regions/', RegionListView.as_view(), name='region_list'),
    path('regions/add/', RegionCreateView.as_view(), name='region_create'),
    path('regions/<str:pk>/edit/', RegionUpdateView.as_view(), name='region_update'),
    path('regions/<str:pk>/delete/', RegionDeleteView.as_view(), name='region_delete'),

    # Department CRUD
    path('departments/', DepartmentListView.as_view(), name='department_list'),
    path('departments/add/', DepartmentCreateView.as_view(), name='department_create'),
    path('departments/<str:pk>/edit/', DepartmentUpdateView.as_view(), name='department_update'),
    path('departments/<str:pk>/delete/', DepartmentDeleteView.as_view(), name='department_delete'),

    # Location CRUD
    path('locations/', LocationListView.as_view(), name='location_list'),
    path('locations/add/', LocationCreateView.as_view(), name='location_create'),
    path('locations/<str:pk>/edit/', LocationUpdateView.as_view(), name='location_update'),
    path('locations/<str:pk>/delete/', LocationDeleteView.as_view(), name='location_delete'),
]
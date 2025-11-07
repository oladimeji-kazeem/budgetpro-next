from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch # To mock email sending

from .models import State, Region, EmployeeRequest, Department, Location

class AccessModelTests(TestCase):
    """
    Test suite for the models in the 'access' application.
    """

    def test_state_id_auto_generation(self):
        """
        Tests that the custom state_id is generated correctly on save.
        The `generate_custom_id` utility should create IDs like 'S001', 'S002', etc.
        """
        # Create a new state without providing a state_id
        state1 = State.objects.create(state_name="California")
        self.assertEqual(state1.state_id, "S001")

        # Create a second state to ensure the counter increments
        state2 = State.objects.create(state_name="Nevada")
        self.assertEqual(state2.state_id, "S002")

    def test_region_with_states_creation(self):
        """Tests creating a Region and associating States with it."""
        state1 = State.objects.create(state_name="California") # ID: S001
        state2 = State.objects.create(state_name="Arizona")    # ID: S002
        region = Region.objects.create(region_name="Southwest") # ID: R001
        region.states.add(state1, state2)

        self.assertEqual(region.region_id, "R001")
        self.assertEqual(region.states.count(), 2)
        self.assertIn(state1, region.states.all())

class AccessViewAndWorkflowTests(TestCase):
    """
    Test suite for views and core workflows in the 'access' application.
    """
    def setUp(self):
        """Set up common objects for view and workflow tests."""
        self.client = Client()
        self.test_user = User.objects.create_user(username='testuser', password='testpassword123')
        self.superuser = User.objects.create_superuser(username='super', password='superpassword', email='approver@test.com')
        
        self.state = State.objects.create(state_name="Test State")
        self.department = Department.objects.create(dept_name="Test Dept")
        self.location = Location.objects.create(location_name="Test Location", state=self.state)

    def test_state_list_view_for_logged_in_user(self):
        """Tests that a logged-in user can see the state list page."""
        self.client.login(username='testuser', password='testpassword123')
        
        # Use reverse() to get the URL, which is more robust than hardcoding it
        response = self.client.get(reverse('access:state_list'))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'access/state_list.html')
        self.assertContains(response, "State Management")
        self.assertContains(response, self.state.state_name)

    @patch('access.views.send_mail') # Mock the send_mail function in views.py
    def test_employee_registration_workflow(self, mock_send_mail):
        """
        Tests the full employee registration workflow:
        1. A POST request to the view creates an EmployeeRequest.
        2. The request status is 'PENDING'.
        3. An approval email is triggered.
        """
        form_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'office_email': 'john.doe@example.com',
            'department': self.department.pk,
            'location': self.location.pk,
        }
        
        response = self.client.post(reverse('access:employee_register'), data=form_data)
        
        # Check that the request was successful and redirected
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))
        
        # Check that the EmployeeRequest object was created correctly
        self.assertTrue(EmployeeRequest.objects.exists())
        request_obj = EmployeeRequest.objects.first()
        self.assertEqual(request_obj.first_name, 'John')
        self.assertEqual(request_obj.status, 'PENDING')
        self.assertEqual(request_obj.approver, self.superuser)
        
        # Check that the email function was called exactly once
        mock_send_mail.assert_called_once()
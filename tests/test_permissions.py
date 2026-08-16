from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.candidates.models import Candidate
from apps.freelancers.models import FreelancerHR


class PermissionTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="pt_admin", password="StrongPass123!", role=User.Role.ADMIN)
        self.recruiter = User.objects.create_user(username="pt_recruiter", password="StrongPass123!", role=User.Role.RECRUITER)
        self.freelancer_user = User.objects.create_user(username="pt_freelancer", password="StrongPass123!", role=User.Role.FREELANCER)

        self.own_freelancer_hr = FreelancerHR.objects.create(name="Owned By pt_freelancer", user=self.freelancer_user)
        self.other_freelancer_hr = FreelancerHR.objects.create(name="Someone Else")

        self.own_candidate = Candidate.objects.create(name="Assigned To Me", freelancer_hr=self.own_freelancer_hr)
        self.other_candidate = Candidate.objects.create(name="Not Assigned To Me", freelancer_hr=self.other_freelancer_hr)

    def test_admin_can_access_activity_logs(self):
        self.client.login(username="pt_admin", password="StrongPass123!")
        response = self.client.get(reverse("activitylog:list"))
        self.assertEqual(response.status_code, 200)

    def test_recruiter_cannot_access_activity_logs(self):
        self.client.login(username="pt_recruiter", password="StrongPass123!")
        response = self.client.get(reverse("activitylog:list"))
        self.assertEqual(response.status_code, 403)

    def test_freelancer_cannot_access_freelancer_management(self):
        self.client.login(username="pt_freelancer", password="StrongPass123!")
        response = self.client.get(reverse("freelancers:list"))
        self.assertEqual(response.status_code, 403)

    def test_freelancer_cannot_access_agent_command_center(self):
        self.client.login(username="pt_freelancer", password="StrongPass123!")
        response = self.client.get(reverse("agents:command_center"))
        self.assertEqual(response.status_code, 403)

    def test_freelancer_sees_only_own_candidates_in_list(self):
        self.client.login(username="pt_freelancer", password="StrongPass123!")
        response = self.client.get(reverse("candidates:list"))
        self.assertEqual(response.status_code, 200)
        names = [c.name for c in response.context["page_obj"].object_list]
        self.assertIn("Assigned To Me", names)
        self.assertNotIn("Not Assigned To Me", names)

    def test_freelancer_cannot_view_unassigned_candidate_detail(self):
        self.client.login(username="pt_freelancer", password="StrongPass123!")
        response = self.client.get(reverse("candidates:detail", args=[self.other_candidate.pk]))
        self.assertEqual(response.status_code, 404)

    def test_freelancer_can_view_own_candidate_detail(self):
        self.client.login(username="pt_freelancer", password="StrongPass123!")
        response = self.client.get(reverse("candidates:detail", args=[self.own_candidate.pk]))
        self.assertEqual(response.status_code, 200)

    def test_recruiter_can_access_candidates_and_placements(self):
        self.client.login(username="pt_recruiter", password="StrongPass123!")
        self.assertEqual(self.client.get(reverse("candidates:list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("placements:list")).status_code, 200)

    def test_only_admin_can_delete_candidate(self):
        self.client.login(username="pt_recruiter", password="StrongPass123!")
        response = self.client.get(reverse("candidates:delete", args=[self.own_candidate.pk]))
        self.assertEqual(response.status_code, 403)

        self.client.logout()
        self.client.login(username="pt_admin", password="StrongPass123!")
        response = self.client.get(reverse("candidates:delete", args=[self.own_candidate.pk]))
        self.assertEqual(response.status_code, 200)

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.candidates.models import Candidate


class CandidateCrudTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="crud_admin", password="StrongPass123!", role=User.Role.ADMIN)
        self.client.login(username="crud_admin", password="StrongPass123!")

    def test_create_candidate(self):
        response = self.client.post(
            reverse("candidates:create"),
            {
                "name": "New Candidate", "cv_status": "RECEIVED_PENDING",
                "source": "MANUAL", "email": "", "phone": "",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Candidate.objects.filter(name="New Candidate").exists())
        candidate = Candidate.objects.get(name="New Candidate")
        self.assertEqual(candidate.created_by, self.admin)

    def test_update_candidate(self):
        candidate = Candidate.objects.create(name="Original Name")
        response = self.client.post(
            reverse("candidates:update", args=[candidate.pk]),
            {"name": "Updated Name", "cv_status": "REVIEWED", "source": "MANUAL", "email": "", "phone": ""},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        candidate.refresh_from_db()
        self.assertEqual(candidate.name, "Updated Name")
        self.assertEqual(candidate.cv_status, "REVIEWED")

    def test_delete_candidate(self):
        candidate = Candidate.objects.create(name="To Be Deleted")
        response = self.client.post(reverse("candidates:delete", args=[candidate.pk]), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Candidate.objects.filter(pk=candidate.pk).exists())

    def test_search_candidate_by_name(self):
        Candidate.objects.create(name="Findable Candidate")
        Candidate.objects.create(name="Different Person")
        response = self.client.get(reverse("candidates:list"), {"q": "Findable"})
        names = [c.name for c in response.context["page_obj"].object_list]
        self.assertIn("Findable Candidate", names)
        self.assertNotIn("Different Person", names)

    def test_filter_candidate_by_cv_status(self):
        Candidate.objects.create(name="Reviewed One", cv_status="REVIEWED")
        Candidate.objects.create(name="Pending One", cv_status="RECEIVED_PENDING")
        response = self.client.get(reverse("candidates:list"), {"cv_status": "REVIEWED"})
        names = [c.name for c in response.context["page_obj"].object_list]
        self.assertIn("Reviewed One", names)
        self.assertNotIn("Pending One", names)

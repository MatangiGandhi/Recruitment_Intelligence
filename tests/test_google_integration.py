import os
from unittest.mock import patch
from django.test import TestCase, override_settings

from services.google_drive_service import MockGoogleDriveService, get_google_drive_service
from services.google_forms_service import MockGoogleFormsService, get_google_forms_service, LiveGoogleFormsService


class GoogleIntegrationMockTests(TestCase):
    def test_factory_returns_mock_service_by_default(self):
        forms_service = get_google_forms_service()
        drive_service = get_google_drive_service()
        self.assertIsInstance(forms_service, MockGoogleFormsService)
        self.assertIsInstance(drive_service, MockGoogleDriveService)

    def test_mock_forms_service_is_always_configured(self):
        service = MockGoogleFormsService()
        self.assertTrue(service.is_configured())

    def test_mock_forms_service_returns_submission_shape(self):
        service = MockGoogleFormsService()
        submission = service.fetch_next_submission()
        self.assertIsNotNone(submission)
        self.assertIn("name", submission)
        self.assertIn("role_applied_for", submission)

    def test_mock_forms_service_eventually_exhausts_queue(self):
        from apps.candidates.models import Candidate

        service = MockGoogleFormsService()
        collected = 0
        while True:
            submission = service.fetch_next_submission()
            if submission is None:
                break
            Candidate.objects.create(name=submission["name"], source=Candidate.Source.GOOGLE_FORM)
            collected += 1
            if collected > 100:  # safety valve against an infinite loop bug
                self.fail("Mock Google Forms queue never exhausted — possible bug.")
        self.assertGreater(collected, 0)

    def test_mock_drive_service_lists_files(self):
        service = MockGoogleDriveService()
        files = service.list_resume_files()
        self.assertTrue(len(files) > 0)
        self.assertIn("file_name", files[0])

    @override_settings(GOOGLE_INTEGRATION_MODE="live", GOOGLE_SERVICE_ACCOUNT_FILE="", GOOGLE_FORM_ID="")
    def test_live_forms_service_reports_not_configured_without_credentials(self):
        service = LiveGoogleFormsService()

        with patch.dict(
            os.environ,
            {
                "GOOGLE_FORM_ID": "",
                "GOOGLE_SERVICE_ACCOUNT_FILE": "",
            },
            clear=False,
        ):
            self.assertFalse(service.is_configured())
import os
import sys
import re
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build


# ============================================================
# PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SCOPES = [
    "https://www.googleapis.com/auth/forms.responses.readonly"
]


# ============================================================
# CONFIGURATION HELPERS
# ============================================================

def get_form_id():
    return os.getenv("GOOGLE_FORM_ID", "").strip()


def get_service_account_file():
    configured_file = os.getenv(
        "GOOGLE_SERVICE_ACCOUNT_FILE",
        ""
    ).strip()

    if not configured_file:
        return None

    path = Path(configured_file)

    if not path.is_absolute():
        path = BASE_DIR / path

    return path


def running_tests():
    """
    Detect Django unittest/test execution.
    """

    if "test" in sys.argv:
        return True

    if "pytest" in sys.modules:
        return True

    if os.getenv("DJANGO_TEST", "").lower() in {
        "1",
        "true",
        "yes",
    }:
        return True

    return False


# ============================================================
# HELPER FUNCTIONS FOR LIVE FORM RESPONSES
# ============================================================

def _get_text_answer(answer):
    """
    Extract a normal text answer from a Google Forms answer object.
    """

    text_answers = answer.get("textAnswers", {})
    answers = text_answers.get("answers", [])

    values = []

    for item in answers:
        value = item.get("value")

        if value is not None:
            value = str(value).strip()

            if value:
                values.append(value)

    if values:
        return values[0]

    return ""


def _get_file_answer(answer):
    """
    Extract uploaded file information from a Google Forms answer.
    """

    file_answers = answer.get("fileUploadAnswers", {})
    answers = file_answers.get("answers", [])

    files = []

    for item in answers:
        file_id = item.get("fileId", "")
        file_name = item.get("fileName", "")
        mime_type = item.get("mimeType", "")

        files.append({
            "file_id": file_id,
            "file_name": file_name,
            "mime_type": mime_type,
        })

    return files


def _looks_like_email(value):
    if not value:
        return False

    return bool(
        re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            value.strip()
        )
    )


def _looks_like_phone(value):
    if not value:
        return False

    digits = re.sub(r"\D", "", value)

    return 10 <= len(digits) <= 15


def _looks_like_linkedin(value):
    if not value:
        return False

    value_lower = value.lower()

    return (
        "linkedin.com" in value_lower
        or value_lower.startswith("linkedin:")
    )


def _looks_like_name(value):
    """
    Heuristic detection of a person's name.

    We intentionally avoid treating generic form options such as
    'Other', 'Yes', 'No', 'Graduate', etc. as names.
    """

    if not value:
        return False

    value = value.strip()

    if len(value) < 3 or len(value) > 100:
        return False

    excluded = {
        "other",
        "yes",
        "no",
        "graduate",
        "post graduate",
        "undergraduate",
        "designer",
        "student",
        "none",
        "n/a",
        "na",
    }

    if value.lower() in excluded:
        return False

    # A person's name normally contains alphabetic words.
    words = value.split()

    if not 2 <= len(words) <= 5:
        return False

    for word in words:
        cleaned = re.sub(r"[^A-Za-z.'-]", "", word)

        if not cleaned:
            return False

    return True


def _looks_like_role(value):
    """
    Basic role detection for common recruitment roles.

    This is intentionally conservative. If no role can be identified,
    the service returns 'Not specified' instead of inventing one.
    """

    if not value:
        return False

    value_lower = value.lower()

    role_keywords = [
        "developer",
        "engineer",
        "designer",
        "analyst",
        "manager",
        "executive",
        "tester",
        "testing",
        "marketing",
        "hr",
        "human resource",
        "accountant",
        "finance",
        "sales",
        "intern",
        "consultant",
        "data scientist",
        "machine learning",
        "software",
        "web",
        "frontend",
        "backend",
        "full stack",
        "python",
        "java",
        "react",
        "django",
    ]

    return any(
        keyword in value_lower
        for keyword in role_keywords
    )


def _normalize_live_submission(form_response):
    """
    Convert Google's raw response structure into the normalized
    structure expected by the recruitment system.

    Raw Google Forms structure:

        responseId
        createTime
        answers
            question_id
                textAnswers
                fileUploadAnswers

    Normalized structure:

        response_id
        timestamp
        answers
        name
        email
        phone
        linkedin
        role_applied_for
        resume_file_id
        resume_file_name
        resume_mime_type
    """

    raw_answers = form_response.get("answers", {})

    text_values = []
    uploaded_files = []

    # --------------------------------------------------------
    # Extract all answers while preserving their order.
    # --------------------------------------------------------

    for question_id, answer in raw_answers.items():

        text_value = _get_text_answer(answer)

        if text_value:
            text_values.append({
                "question_id": question_id,
                "value": text_value,
            })

        file_values = _get_file_answer(answer)

        for file_info in file_values:
            uploaded_files.append({
                "question_id": question_id,
                **file_info,
            })

    # --------------------------------------------------------
    # Detect standard candidate fields.
    # --------------------------------------------------------

    email = ""

    for item in text_values:
        if _looks_like_email(item["value"]):
            email = item["value"]
            break

    phone = ""

    for item in text_values:
        value = item["value"]

        if value == email:
            continue

        if _looks_like_phone(value):
            phone = value
            break

    linkedin = ""

    for item in text_values:
        value = item["value"]

        if _looks_like_linkedin(value):
            linkedin = value
            break

    # --------------------------------------------------------
    # Detect candidate name.
    # --------------------------------------------------------

    name = ""

    # First try a likely human-name answer.
    for item in reversed(text_values):
        value = item["value"]

        if value in {email, phone, linkedin}:
            continue

        if _looks_like_name(value):
            name = value
            break

    # If no name was found, attempt to derive it from resume
    # filename.
    if not name and uploaded_files:

        filename = uploaded_files[0].get(
            "file_name",
            ""
        )

        filename_without_ext = Path(filename).stem

        # Remove common resume-related words.
        cleaned = re.sub(
            r"(?i)\b(resume|cv|curriculum vitae)\b",
            "",
            filename_without_ext
        )

        cleaned = re.sub(
            r"[_\-]+",
            " ",
            cleaned
        )

        cleaned = re.sub(
            r"\s+",
            " ",
            cleaned
        ).strip()

        if _looks_like_name(cleaned):
            name = cleaned

    if not name:
        name = "Unknown Candidate"

    # --------------------------------------------------------
    # Detect applied role.
    # --------------------------------------------------------

    role_applied_for = ""

    for item in text_values:

        value = item["value"]

        if value in {
            email,
            phone,
            linkedin,
            name,
        }:
            continue

        if _looks_like_role(value):
            role_applied_for = value
            break

    if not role_applied_for:
        role_applied_for = "Not specified"

    # --------------------------------------------------------
    # Resume information.
    # --------------------------------------------------------

    resume_file_id = ""
    resume_file_name = ""
    resume_mime_type = ""

    if uploaded_files:

        first_file = uploaded_files[0]

        resume_file_id = first_file.get(
            "file_id",
            ""
        )

        resume_file_name = first_file.get(
            "file_name",
            ""
        )

        resume_mime_type = first_file.get(
            "mime_type",
            ""
        )

    # --------------------------------------------------------
    # Return normalized submission.
    # --------------------------------------------------------

    return {
        "response_id": form_response.get(
            "responseId",
            ""
        ),

        "timestamp": form_response.get(
            "createTime",
            ""
        ),

        # Keep original Google Forms answers for traceability.
        "answers": raw_answers,

        # Normalized candidate fields.
        "name": name,
        "email": email,
        "phone": phone,
        "linkedin": linkedin,

        "role_applied_for": role_applied_for,

        "resume_file_id": resume_file_id,
        "resume_file_name": resume_file_name,
        "resume_mime_type": resume_mime_type,

        # Additional useful fields.
        "job_role": role_applied_for,
        "skills": [],
    }


# ============================================================
# BASE SERVICE
# ============================================================

class BaseGoogleFormsService:

    mode = "base"

    def is_configured(self):
        raise NotImplementedError

    def fetch_next_submission(self):
        raise NotImplementedError


# ============================================================
# MOCK GOOGLE FORMS SERVICE
# ============================================================

class MockGoogleFormsService(BaseGoogleFormsService):

    mode = "mock"

    def __init__(self):

        self._submissions = [
            {
                "response_id": "mock_response_001",
                "timestamp": "2026-08-01T10:00:00Z",

                "answers": {
                    "full_name": "Demo Candidate 1",
                    "email": "candidate1@example.com",
                    "phone": "9999999999",
                    "city": "Vadodara",
                    "role_applied_for": "Python Developer",
                    "resume_url": "",
                },

                "name": "Demo Candidate 1",
                "email": "candidate1@example.com",
                "phone": "9999999999",
                "city": "Vadodara",
                "role_applied_for": "Python Developer",
                "resume_file_id": "mock_resume_001",
                "resume_file_name": "Demo Candidate 1 - Resume.pdf",
                "job_role": "Python Developer",
                "experience": "2 years",

                "skills": [
                    "Python",
                    "Django",
                    "SQL",
                ],
            },

            {
                "response_id": "mock_response_002",
                "timestamp": "2026-08-01T11:00:00Z",

                "answers": {
                    "full_name": "Demo Candidate 2",
                    "email": "candidate2@example.com",
                    "phone": "9999999998",
                    "city": "Ahmedabad",
                    "role_applied_for": "Data Analyst",
                    "resume_url": "",
                },

                "name": "Demo Candidate 2",
                "email": "candidate2@example.com",
                "phone": "9999999998",
                "city": "Ahmedabad",
                "role_applied_for": "Data Analyst",
                "resume_file_id": "mock_resume_002",
                "resume_file_name": "Demo Candidate 2 - Resume.pdf",
                "job_role": "Data Analyst",
                "experience": "1 year",

                "skills": [
                    "Python",
                    "SQL",
                    "Power BI",
                ],
            },
        ]

    def is_configured(self):
        return True

    def fetch_next_submission(self):

        if not self._submissions:
            return None

        return self._submissions.pop(0)


# ============================================================
# LIVE GOOGLE FORMS SERVICE
# ============================================================

class LiveGoogleFormsService(BaseGoogleFormsService):

    mode = "live"

    def is_configured(self):
        """
        Live Google Forms integration.

        Automated tests must NEVER consider the live service
        configured, even when real credentials exist.
        """

        if running_tests():
            return False

        form_id = get_form_id()
        credentials_file = get_service_account_file()

        if not form_id:
            return False

        if credentials_file is None:
            return False

        if not credentials_file.exists():
            return False

        if not credentials_file.is_file():
            return False

        return True

    def _get_service(self):

        if running_tests():
            raise RuntimeError(
                "Live Google Forms service cannot be used "
                "during automated tests."
            )

        form_id = get_form_id()
        credentials_file = get_service_account_file()

        if not form_id:
            raise ValueError(
                "GOOGLE_FORM_ID is not configured."
            )

        if credentials_file is None:
            raise ValueError(
                "GOOGLE_SERVICE_ACCOUNT_FILE is not configured."
            )

        if not credentials_file.exists():
            raise FileNotFoundError(
                "Google service account file not found: "
                f"{credentials_file}"
            )

        credentials = (
            service_account.Credentials
            .from_service_account_file(
                str(credentials_file),
                scopes=SCOPES,
            )
        )

        return build(
            "forms",
            "v1",
            credentials=credentials,
            cache_discovery=False,
        )

    def fetch_next_submission(self):
        """
        Fetch the newest Google Forms submission.

        Responses are explicitly sorted by createTime descending,
        so the newest submission is selected.
        """

        if not self.is_configured():
            raise ValueError(
                "Google Forms integration is not configured."
            )

        service = self._get_service()

        response = (
            service.forms()
            .responses()
            .list(
                formId=get_form_id()
            )
            .execute()
        )

        responses = response.get(
            "responses",
            []
        )

        if not responses:
            return None

        responses.sort(
            key=lambda item: item.get(
                "createTime",
                ""
            ),
            reverse=True,
        )

        form_response = responses[0]

        return _normalize_live_submission(
            form_response
        )

# ============================================================
# FACTORY
# ============================================================

def get_google_forms_service():
    """
    Return the appropriate Google Forms service.

    Rules:
    1. Automated tests ALWAYS use the mock service.
    2. Normal application execution respects
       GOOGLE_FORMS_INTEGRATION_MODE.
    3. Live Google Forms integration therefore remains
       available for the actual application.
    """

    # --------------------------------------------------------
    # TEST SAFETY
    # --------------------------------------------------------
    # Never allow automated tests to use the real Google
    # Forms integration, even if .env contains:
    #
    # GOOGLE_FORMS_INTEGRATION_MODE=live
    #
    if running_tests():
        return MockGoogleFormsService()

    # --------------------------------------------------------
    # NORMAL APPLICATION MODE
    # --------------------------------------------------------
    mode = os.getenv(
        "GOOGLE_FORMS_INTEGRATION_MODE",
        "mock",
    ).strip().lower()

    if mode == "live":
        return LiveGoogleFormsService()

    return MockGoogleFormsService()
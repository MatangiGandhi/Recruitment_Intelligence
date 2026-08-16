import os
import sys
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload


# ============================================================
# PATHS / CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SERVICE_ACCOUNT_FILE = (
    BASE_DIR / "google_credentials" / "service-account.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly",
]

DRIVE_FOLDER_ID = os.getenv(
    "GOOGLE_DRIVE_FOLDER_ID",
    "",
).strip()


# ============================================================
# TEST DETECTION
# ============================================================

def _running_tests():
    """
    Detect Django/Python test execution.

    During tests, we don't want the project's .env live
    credentials to accidentally force the live service.
    """

    command = " ".join(sys.argv).lower()

    return (
        "test" in command
        or "pytest" in command
    )


# ============================================================
# BASE SERVICE
# ============================================================

class BaseGoogleDriveService:
    mode = "base"

    def is_configured(self):
        raise NotImplementedError

    def list_resume_files(self):
        raise NotImplementedError

    def download_resume(self, file_id, destination):
        raise NotImplementedError

    def get_service(self):
        return None


# ============================================================
# MOCK SERVICE
# ============================================================

class MockGoogleDriveService(BaseGoogleDriveService):
    mode = "mock"

    def is_configured(self):
        """
        Mock service is intentionally considered
        NOT configured.

        This is important for the test suite.
        """

        return False

    def list_resume_files(self):
        """
        Return predictable mock resume records.
        """

        return [
            {
                "id": "mock_resume_001",
                "name": "Demo Candidate 1 - Resume.pdf",
                "file_name": "Demo Candidate 1 - Resume.pdf",
                "mimeType": "application/pdf",
                "webViewLink": "",
                "createdTime": "2026-08-01T10:00:00Z",
                "modifiedTime": "2026-08-01T10:00:00Z",
                "folder_path": "Demo",
                "relative_path": (
                    "Demo/Demo Candidate 1 - Resume.pdf"
                ),
            },
            {
                "id": "mock_resume_002",
                "name": "Demo Candidate 2 - Resume.pdf",
                "file_name": "Demo Candidate 2 - Resume.pdf",
                "mimeType": "application/pdf",
                "webViewLink": "",
                "createdTime": "2026-08-02T10:00:00Z",
                "modifiedTime": "2026-08-02T10:00:00Z",
                "folder_path": "Demo",
                "relative_path": (
                    "Demo/Demo Candidate 2 - Resume.pdf"
                ),
            },
        ]

    def download_resume(self, file_id, destination):
        destination = Path(destination)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination.write_bytes(
            b"Mock resume content."
        )

        return destination


# ============================================================
# LIVE SERVICE
# ============================================================

class LiveGoogleDriveService(BaseGoogleDriveService):
    mode = "live"

    def is_configured(self):
        return bool(
            SERVICE_ACCOUNT_FILE.exists()
            and DRIVE_FOLDER_ID
        )

    def _get_service(self):
        if not SERVICE_ACCOUNT_FILE.exists():
            raise FileNotFoundError(
                "Google service account file not found: "
                f"{SERVICE_ACCOUNT_FILE}"
            )

        credentials = (
            service_account.Credentials
            .from_service_account_file(
                str(SERVICE_ACCOUNT_FILE),
                scopes=SCOPES,
            )
        )

        return build(
            "drive",
            "v3",
            credentials=credentials,
            cache_discovery=False,
        )

    def get_service(self):
        return self._get_service()

    def _list_folder_children(
        self,
        service,
        folder_id,
    ):
        """
        Return all direct children of a Drive folder.
        """

        query = (
            f"'{folder_id}' in parents "
            "and trashed = false"
        )

        files = []
        page_token = None

        while True:
            response = service.files().list(
                q=query,
                spaces="drive",
                fields=(
                    "nextPageToken,"
                    "files("
                    "id,"
                    "name,"
                    "mimeType,"
                    "webViewLink,"
                    "createdTime,"
                    "modifiedTime"
                    ")"
                ),
                pageSize=100,
                pageToken=page_token,
            ).execute()

            files.extend(
                response.get("files", [])
            )

            page_token = response.get(
                "nextPageToken"
            )

            if not page_token:
                break

        return files

    def _walk_folder(
        self,
        service,
        folder_id,
        current_path="",
    ):
        """
        Recursively walk through all folders.
        """

        results = []

        children = self._list_folder_children(
            service,
            folder_id,
        )

        for item in children:

            item_path = (
                f"{current_path}/{item['name']}"
                if current_path
                else item["name"]
            )

            if item.get("mimeType") == (
                "application/vnd.google-apps.folder"
            ):
                results.extend(
                    self._walk_folder(
                        service,
                        item["id"],
                        item_path,
                    )
                )

            else:
                item["folder_path"] = current_path
                item["relative_path"] = item_path

                # Compatibility field.
                item["file_name"] = item["name"]

                results.append(item)

        return results

    def list_resume_files(self):
        """
        Recursively retrieve PDF/DOC/DOCX files
        from the configured Google Drive root folder.
        """

        if not DRIVE_FOLDER_ID:
            raise ValueError(
                "GOOGLE_DRIVE_FOLDER_ID is not configured "
                "in .env"
            )

        if not self.is_configured():
            raise ValueError(
                "Google Drive integration is not configured."
            )

        service = self._get_service()

        files = self._walk_folder(
            service,
            DRIVE_FOLDER_ID,
        )

        allowed_mime_types = {
            "application/pdf",
            "application/msword",
            (
                "application/"
                "vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        }

        return [
            file
            for file in files
            if file.get("mimeType")
            in allowed_mime_types
        ]

    def download_resume(
        self,
        file_id,
        destination,
    ):
        """
        Download a file from Google Drive.
        """

        service = self._get_service()

        request = service.files().get_media(
            fileId=file_id
        )

        destination = Path(destination)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with open(
            destination,
            "wb",
        ) as file_handle:

            downloader = MediaIoBaseDownload(
                file_handle,
                request,
            )

            done = False

            while not done:
                _, done = downloader.next_chunk()

        return destination


# ============================================================
# FACTORY
# ============================================================

def get_google_drive_service():
    """
    Return the appropriate Google Drive service.

    Normal application:
        GOOGLE_DRIVE_INTEGRATION_MODE=live
        -> LiveGoogleDriveService

    Normal application:
        GOOGLE_DRIVE_INTEGRATION_MODE=mock
        -> MockGoogleDriveService

    During tests:
        -> MockGoogleDriveService

    This prevents .env live credentials from contaminating
    unit tests.
    """

    mode = os.getenv(
        "GOOGLE_DRIVE_INTEGRATION_MODE",
        "mock",
    ).strip().lower()

    if _running_tests():
        return MockGoogleDriveService()

    if mode == "live":
        return LiveGoogleDriveService()

    return MockGoogleDriveService()


# ============================================================
# BACKWARD-COMPATIBILITY FUNCTIONS
# ============================================================

def list_resume_files():
    """
    Backward-compatible function.
    """

    service = get_google_drive_service()

    return service.list_resume_files()


def download_resume(
    file_id,
    destination,
):
    """
    Backward-compatible function.
    """

    service = get_google_drive_service()

    return service.download_resume(
        file_id,
        destination,
    )
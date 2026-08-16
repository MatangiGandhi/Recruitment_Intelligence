from .base import AgentResult, BaseAgent


class ResumeCollectionAgent(BaseAgent):
    """
    Resume Collection Agent

    Responsibilities:
    1. Fetch the next Google Form submission.
    2. Normalize candidate information.
    3. Prepare candidate creation data.
    4. Create/update Candidate safely.
    5. Link the candidate to the AgentExecutionLog.
    """

    agent_name = "RESUME_COLLECTION"

    @staticmethod
    def _first_value(payload, *keys):
        """
        Return the first non-empty value found in payload
        for the supplied possible field names.
        """
        if not isinstance(payload, dict):
            return ""

        for key in keys:
            value = payload.get(key)

            if value is not None:
                value = str(value).strip()

                if value:
                    return value

        return ""

    @staticmethod
    def _get_job_role(role_text):
        """
        Resolve the submitted role text to an existing JobRole.

        Returns None when:
        - role is empty
        - JobRole model is unavailable
        - no matching role exists

        This keeps the agent safe instead of creating invalid
        foreign-key relationships.
        """
        if not role_text:
            return None

        try:
            from apps.jobs.models import JobRole
        except Exception:
            return None

        role_text = str(role_text).strip()

        if not role_text:
            return None

        # Exact case-insensitive match first.
        job_role = (
            JobRole.objects
            .filter(title__iexact=role_text)
            .first()
        )

        if job_role:
            return job_role

        # Some projects may use role_title instead of title.
        try:
            job_role = (
                JobRole.objects
                .filter(role_title__iexact=role_text)
                .first()
            )

            if job_role:
                return job_role
        except Exception:
            pass

        return None

    def process(self, candidate=None, **kwargs):
        """
        Fetch and normalize one Google Form submission.

        No database changes are made here.
        Database changes happen in apply_changes().
        """
        from services.google_forms_service import get_google_forms_service

        service = get_google_forms_service()

        # ---------------------------------------------------------
        # Fetch next Google Form submission
        # ---------------------------------------------------------
        submission = service.fetch_next_submission()

        # ---------------------------------------------------------
        # No new submission
        # ---------------------------------------------------------
        if not submission:
            return AgentResult(
                success=True,
                output_summary=(
                    "No new Google Form submissions waiting in "
                    "the intake queue."
                ),
            )

        # ---------------------------------------------------------
        # Normalize candidate fields
        # ---------------------------------------------------------
        name = self._first_value(
            submission,
            "name",
            "candidate_name",
            "full_name",
            "fullName",
            "Name",
            "Candidate Name",
            "Candidate_Name",
        )

        email = self._first_value(
            submission,
            "email",
            "candidate_email",
            "email_address",
            "Email",
            "Email Address",
            "Candidate Email",
        )

        phone = self._first_value(
            submission,
            "phone",
            "phone_number",
            "mobile",
            "mobile_number",
            "Phone",
            "Phone Number",
            "Mobile",
            "Mobile Number",
        )

        role_applied_for = self._first_value(
            submission,
            "role_applied_for",
            "role",
            "job_role",
            "job_title",
            "position",
            "Role Applied For",
            "Job Role",
            "Job Title",
            "Position",
        )

        # ---------------------------------------------------------
        # Resume information
        # ---------------------------------------------------------
        resume_file_name = self._first_value(
            submission,
            "resume_file_name",
            "resume_filename",
            "resume_name",
            "file_name",
            "resume",
            "Resume",
            "Resume File",
            "Resume Filename",
        )

        resume_file_id = self._first_value(
            submission,
            "resume_file_id",
            "file_id",
            "drive_file_id",
            "google_drive_file_id",
        )

        resume_mime_type = self._first_value(
            submission,
            "resume_mime_type",
            "mime_type",
            "file_mime_type",
        )

        response_id = self._first_value(
            submission,
            "response_id",
            "responseId",
            "google_response_id",
        )

        # ---------------------------------------------------------
        # Optional additional fields
        # ---------------------------------------------------------
        city = self._first_value(
            submission,
            "city",
            "City",
            "candidate_city",
            "location",
        )

        linkedin = self._first_value(
            submission,
            "linkedin",
            "linkedin_url",
            "LinkedIn",
            "LinkedIn URL",
        )

        # ---------------------------------------------------------
        # Validate candidate name
        # ---------------------------------------------------------
        if not name:
            available_keys = ", ".join(
                str(key) for key in submission.keys()
            )

            return AgentResult(
                success=False,
                output_summary=(
                    "Google Form submission was received, but the "
                    "candidate name field could not be identified. "
                    f"Available fields: {available_keys}"
                ),
                requires_human_approval=False,
            )

        # ---------------------------------------------------------
        # Create normalized payload
        # ---------------------------------------------------------
        normalized_submission = {
            "name": name,
            "email": email,
            "phone": phone,
            "role_applied_for": role_applied_for,
            "resume_file_name": resume_file_name,
            "resume_file_id": resume_file_id,
            "resume_mime_type": resume_mime_type,
            "response_id": response_id,
            "city": city,
            "linkedin": linkedin,
            "raw_submission": submission,
        }

        role_text = (
            role_applied_for
            if role_applied_for
            else "Not specified"
        )

        resume_text = (
            resume_file_name
            if resume_file_name
            else "No resume file identified"
        )

        return AgentResult(
            success=True,
            output_summary=(
                f"Collected new intake submission: '{name}' "
                f"applying for '{role_text}'. "
                f"Resume: '{resume_text}'. "
                "Candidate record ready to be created with "
                "CV Status = Received - Pending, "
                "source = Google Form Intake."
            ),
            requires_human_approval=False,
            proposed_changes={
                "create_candidate": normalized_submission
            },
        )

    def apply_changes(self, log, changes):
        """
        Create or update Candidate from the normalized
        Google Form submission.
        """
        payload = changes.get("create_candidate")

        if not payload:
            return

        from apps.candidates.models import Candidate

        # ---------------------------------------------------------
        # Extract values
        # ---------------------------------------------------------
        name = str(
            payload.get("name", "")
        ).strip()

        email = str(
            payload.get("email", "")
        ).strip()

        phone = str(
            payload.get("phone", "")
        ).strip()

        role_applied_for = str(
            payload.get("role_applied_for", "")
        ).strip()

        resume_file_name = str(
            payload.get("resume_file_name", "")
        ).strip()

        # ---------------------------------------------------------
        # Validate name
        # ---------------------------------------------------------
        if not name:
            raise ValueError(
                "Cannot create candidate because candidate "
                "name is missing."
            )

        # ---------------------------------------------------------
        # Resolve JobRole
        # ---------------------------------------------------------
        job_role = self._get_job_role(
            role_applied_for
        )

        # ---------------------------------------------------------
        # Find existing candidate by email
        # ---------------------------------------------------------
        candidate = None

        if email:
            candidate = (
                Candidate.objects
                .filter(email__iexact=email)
                .first()
            )

        # ---------------------------------------------------------
        # Create candidate
        # ---------------------------------------------------------
        if candidate is None:

            candidate_data = {
                "name": name,
                "email": email,
                "phone": phone,
                "cv_status": Candidate.CVStatus.RECEIVED_PENDING,
                "source": Candidate.Source.GOOGLE_FORM,
            }

            # Add JobRole only if a matching role exists.
            if job_role is not None:
                candidate_data["job_role"] = job_role

            candidate = Candidate.objects.create(
                **candidate_data
            )

        # ---------------------------------------------------------
        # Update existing candidate
        # ---------------------------------------------------------
        else:

            changed_fields = []

            if not candidate.name and name:
                candidate.name = name
                changed_fields.append("name")

            if not candidate.email and email:
                candidate.email = email
                changed_fields.append("email")

            if not candidate.phone and phone:
                candidate.phone = phone
                changed_fields.append("phone")

            if (
                job_role is not None
                and getattr(candidate, "job_role_id", None)
                is None
            ):
                candidate.job_role = job_role
                changed_fields.append("job_role")

            if changed_fields:

                if hasattr(candidate, "updated_at"):
                    changed_fields.append("updated_at")

                candidate.save(
                    update_fields=changed_fields
                )

        # ---------------------------------------------------------
        # Resume file handling
        #
        # We intentionally do NOT assign a Google Drive filename
        # directly to a Django FileField. A FileField requires an
        # actual uploaded/local file object.
        #
        # Google Drive resume metadata remains available through
        # the agent payload/log flow.
        # ---------------------------------------------------------

        # ---------------------------------------------------------
        # Link candidate to AgentExecutionLog
        # ---------------------------------------------------------
        log.candidate = candidate
        log.save(
            update_fields=["candidate"]
        )
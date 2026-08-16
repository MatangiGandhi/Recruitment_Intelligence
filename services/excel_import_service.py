"""
Excel-to-SQL Server (or SQLite) import/seed mechanism.

Reads the "Recruitment Data" sheet from the supplied Website_data.xlsx and
creates/updates FreelancerHR, ClientCompany, JobRole, Candidate, Placement,
and FinancialTransaction records. Idempotent: re-running the import
updates existing rows (matched on the original Excel "Sr No") instead of
duplicating them, so `python manage.py import_excel_data` is safe to run
more than once.
"""
from datetime import datetime

import openpyxl
from django.db import transaction

REQUIRED_HEADERS = [
    "Sr No", "Candidate Name", "CV Status", "Freelancer HR Name", "Client Company",
    "Role Applied For", "Date Assigned", "Placement Status",
    "Amount Charged to Company (INR)", "Candidate Payment (INR)",
    "Freelancer Remuneration - 50% (INR)", "Net Amount Left with ZesTechinc (INR)",
]

CV_STATUS_MAP = {
    "Received - Pending": "RECEIVED_PENDING",
    "Reviewed": "REVIEWED",
    "Shortlisted": "SHORTLISTED",
    "Rejected": "REJECTED",
}

PLACEMENT_STATUS_MAP = {
    "Not Placed": "NOT_PLACED",
    "Placed": "PLACED",
    "In Process": "IN_PROCESS",
    "CV Not Worked On": "CV_NOT_WORKED_ON",
}


class ExcelImportError(Exception):
    pass


class ExcelImportResult:
    def __init__(self):
        self.rows_processed = 0
        self.candidates_created = 0
        self.candidates_updated = 0
        self.candidates_skipped = 0
        self.freelancers_created = 0
        self.clients_created = 0
        self.roles_created = 0
        self.errors = []


def _parse_date(value):
    if value is None:
        return None
    if hasattr(value, "date"):
        return value.date()
    if isinstance(value, str):
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(value.strip(), fmt).date()
            except ValueError:
                continue
    return None


def import_excel_file(filepath, created_by=None) -> ExcelImportResult:
    from apps.candidates.models import Candidate
    from apps.clients.models import ClientCompany
    from apps.freelancers.models import FreelancerHR
    from apps.jobs.models import JobRole
    from apps.placements.models import FinancialTransaction, Placement

    wb = openpyxl.load_workbook(filepath, data_only=True)
    if "Recruitment Data" not in wb.sheetnames:
        raise ExcelImportError("Expected sheet 'Recruitment Data' was not found in the workbook.")

    ws = wb["Recruitment Data"]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise ExcelImportError("Sheet 'Recruitment Data' is empty.")

    header = [str(h).strip() if h is not None else "" for h in rows[0]]
    missing = [h for h in REQUIRED_HEADERS if h not in header]
    if missing:
        raise ExcelImportError(f"Missing required column(s): {', '.join(missing)}")

    result = ExcelImportResult()

    with transaction.atomic():
        for raw_row in rows[1:]:
            if raw_row is None or all(v is None for v in raw_row):
                continue
            data = dict(zip(header, raw_row))
            result.rows_processed += 1

            try:
                name = (data.get("Candidate Name") or "").strip()
                if not name:
                    result.candidates_skipped += 1
                    continue

                freelancer = None
                freelancer_name = (data.get("Freelancer HR Name") or "").strip()
                if freelancer_name:
                    freelancer, created = FreelancerHR.objects.get_or_create(name=freelancer_name)
                    if created:
                        result.freelancers_created += 1

                client = None
                client_name = (data.get("Client Company") or "").strip()
                if client_name:
                    client, created = ClientCompany.objects.get_or_create(name=client_name)
                    if created:
                        result.clients_created += 1

                role = None
                role_title = (data.get("Role Applied For") or "").strip()
                if role_title:
                    role, created = JobRole.objects.get_or_create(title=role_title)
                    if created:
                        result.roles_created += 1

                cv_status_raw = (data.get("CV Status") or "").strip()
                cv_status = CV_STATUS_MAP.get(cv_status_raw, Candidate.CVStatus.RECEIVED_PENDING)

                date_assigned = _parse_date(data.get("Date Assigned"))

                defaults = dict(
                    name=name,
                    cv_status=cv_status,
                    freelancer_hr=freelancer,
                    client_company=client,
                    job_role=role,
                    date_assigned=date_assigned,
                    source=Candidate.Source.EXCEL_IMPORT,
                    created_by=created_by,
                )

                sr_no = data.get("Sr No")
                if sr_no is not None:
                    candidate, created = Candidate.objects.update_or_create(
                        source_sr_no=int(sr_no), defaults=defaults
                    )
                else:
                    candidate = Candidate.objects.create(**defaults)
                    created = True

                result.candidates_created += 1 if created else 0
                result.candidates_updated += 0 if created else 1

                placement_status_raw = (data.get("Placement Status") or "").strip()
                placement_status = PLACEMENT_STATUS_MAP.get(placement_status_raw, Placement.Status.IN_PROCESS)
                Placement.objects.update_or_create(candidate=candidate, defaults={"status": placement_status})

                FinancialTransaction.objects.update_or_create(
                    candidate=candidate,
                    defaults=dict(
                        amount_charged_to_company=data.get("Amount Charged to Company (INR)") or 0,
                        candidate_payment=data.get("Candidate Payment (INR)") or 0,
                        freelancer_remuneration=data.get("Freelancer Remuneration - 50% (INR)") or 0,
                        net_amount_retained=data.get("Net Amount Left with ZesTechinc (INR)") or 0,
                    ),
                )
            except Exception as exc:  # keep importing the remaining rows
                result.errors.append(f"Row (Sr No={data.get('Sr No')}, Name={data.get('Candidate Name')}): {exc}")

    return result

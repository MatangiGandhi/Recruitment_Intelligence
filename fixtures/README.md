# fixtures/

Reserved for Django fixture files (`python manage.py dumpdata` /
`loaddata`) if you want to snapshot additional demo/test data beyond the
Excel-based seed mechanism.

The primary seed mechanism for this project is the Excel importer:
`python manage.py import_excel_data` (see `services/excel_import_service.py`
and `database/seed_data/Website_data.xlsx`) — not fixtures.

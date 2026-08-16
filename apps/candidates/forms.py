from django import forms

from .models import Candidate


class CandidateForm(forms.ModelForm):
    """Full edit form — Admin / Internal Recruiter."""

    class Meta:
        model = Candidate
        fields = [
            "name", "cv_status", "freelancer_hr", "client_company", "job_role",
            "date_assigned", "email", "phone", "resume_file", "assigned_recruiter", "source",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
            "cv_status": forms.Select(attrs={"class": "form-select"}),
            "freelancer_hr": forms.Select(attrs={"class": "form-select"}),
            "client_company": forms.Select(attrs={"class": "form-select"}),
            "job_role": forms.Select(attrs={"class": "form-select"}),
            "date_assigned": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "resume_file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "assigned_recruiter": forms.Select(attrs={"class": "form-select"}),
            "source": forms.Select(attrs={"class": "form-select"}),
        }


class FreelancerCandidateStatusForm(forms.ModelForm):
    """
    Limited edit form for the Freelancer HR role — only CV status and the
    candidate's own contact details, on candidates assigned to them.
    """

    class Meta:
        model = Candidate
        fields = ["cv_status", "email", "phone"]
        widgets = {
            "cv_status": forms.Select(attrs={"class": "form-select"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
        }


class CandidateFilterForm(forms.Form):
    q = forms.CharField(required=False)
    cv_status = forms.ChoiceField(required=False, choices=[("", "All CV Statuses")] + list(Candidate.CVStatus.choices))
    placement_status = forms.CharField(required=False)
    client = forms.CharField(required=False)
    freelancer = forms.CharField(required=False)
    job_role = forms.CharField(required=False)

from django import forms

from .models import FinancialTransaction, Placement


class PlacementForm(forms.ModelForm):
    class Meta:
        model = Placement
        fields = ["status", "placement_date", "notes"]
        widgets = {
            "status": forms.Select(attrs={"class": "form-select"}),
            "placement_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class FinancialTransactionForm(forms.ModelForm):
    class Meta:
        model = FinancialTransaction
        fields = ["amount_charged_to_company", "candidate_payment", "freelancer_remuneration", "net_amount_retained"]
        widgets = {
            "amount_charged_to_company": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "candidate_payment": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "freelancer_remuneration": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "net_amount_retained": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }

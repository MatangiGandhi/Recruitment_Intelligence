from django import forms
from .models import JobRole


class JobRoleForm(forms.ModelForm):
    class Meta:
        model = JobRole
        fields = ["title", "department", "description", "is_active"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

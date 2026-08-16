from django import forms
from .models import FreelancerHR


class FreelancerHRForm(forms.ModelForm):
    class Meta:
        model = FreelancerHR
        fields = ["name", "email", "phone", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "email@example.com"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+91 ..."}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

from django import forms

from .models import FollowUp, Interview


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ["candidate", "scheduled_at", "interviewer_name", "mode", "status", "feedback"]
        widgets = {
            "candidate": forms.Select(attrs={"class": "form-select"}),
            "scheduled_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "interviewer_name": forms.TextInput(attrs={"class": "form-control"}),
            "mode": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "feedback": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class FollowUpForm(forms.ModelForm):
    class Meta:
        model = FollowUp
        fields = ["candidate", "follow_up_date", "method", "notes", "next_action_date"]
        widgets = {
            "candidate": forms.Select(attrs={"class": "form-select"}),
            "follow_up_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "method": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "next_action_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }

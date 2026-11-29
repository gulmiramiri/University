from django import forms

from .models import Complaint


class ComplaintForm(forms.ModelForm):
    """Validate complaint details and save them through the Django ORM."""

    class Meta:
        model = Complaint
        fields = [
            "name", "phone", "subject", "description",
            "assigned_to", "status", "resolution_notes",
        ]
        widgets = {
            "phone": forms.TextInput(attrs={"type": "tel"}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "resolution_notes": forms.Textarea(attrs={"rows": 3}),
        }

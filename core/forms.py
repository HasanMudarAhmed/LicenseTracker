from django import forms
from .models import License

class LicenseForm(forms.ModelForm):
    # Make it explicitly optional at the form level
    seats_used = forms.IntegerField(required=False, min_value=0)

    class Meta:
        model = License
        fields = ["name", "start_date", "end_date", "details", "seats_total", "seats_used"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "details": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_seats_used(self):
        v = self.cleaned_data.get("seats_used")
        if v in (None, ""):
            return 0  # default to 0 when left empty
        # Optional sanity check: used cannot exceed total
        total = self.cleaned_data.get("seats_total") or 0
        if v > total:
            raise forms.ValidationError("Seats used cannot exceed seats total.")
        return v

from django import forms
from newsletters.models import Newsletter


class NewsletterForm(forms.ModelForm):
    """Form for creating and editing curated newsletters."""

    class Meta:
        model = Newsletter
        fields = ("title", "description", "articles")
        widgets = {"description": forms.Textarea(attrs={"rows": 6})}

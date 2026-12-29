from django import forms
from articles.models import Article


class ArticleForm(forms.ModelForm):
    """Form for journalist article submission and editing."""

    def __init__(self, *args, user=None, **kwargs):
        """Restrict journalist publisher choices to their publishers."""
        super().__init__(*args, **kwargs)
        if user is not None and user.role == "JOURNALIST":
            self.fields["publisher"].queryset = (
                user.journalist_publishers.all()
            )

    class Meta:
        model = Article
        fields = ("title", "content", "publisher")
        widgets = {"content": forms.Textarea(attrs={"rows": 8})}

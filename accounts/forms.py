from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import User


class RegistrationForm(UserCreationForm):
    """Registration form that exposes safe role selection."""

    class Meta:
        model = User
        fields = ("username", "email", "role")

    def clean_role(self):
        """Prevent public registration as an editor."""
        role = self.cleaned_data["role"]
        if role == User.Role.EDITOR:
            raise forms.ValidationError(
                "Editor accounts must be created by an administrator."
            )
        return role

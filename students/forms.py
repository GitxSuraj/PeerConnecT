from django import forms
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User

from .models import (
    ChatMessage,
    DoubtReply,
    DoubtThread,
    HackathonPost,
    Note,
    StudentProfile,
    StudySessionPost,
    Subject,
)


def email_domain(email):
    return email.split("@", 1)[1].strip().lower()


def is_college_email(email):
    domain = email_domain(email)
    return any(domain.endswith(suffix) for suffix in settings.ALLOWED_COLLEGE_EMAIL_SUFFIXES)


class StudentSignUpForm(forms.Form):
    first_name = forms.CharField(max_length=80)
    last_name = forms.CharField(max_length=80)
    email = forms.EmailField(
        help_text="Use your official college email.",
        widget=forms.TextInput(attrs={"autocomplete": "email"}),
    )
    university = forms.CharField(max_length=120)
    major = forms.CharField(max_length=120, required=False)
    year = forms.ChoiceField(choices=[("", "Select year")] + StudentProfile.YEAR_CHOICES, required=False)
    skills = forms.CharField(max_length=180, required=False, help_text="Example: Python, UI design, finance")
    bio = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not is_college_email(email):
            raise forms.ValidationError("Please use an official college email like .edu, .edu.in, or .ac.in.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already exists for this email.")
        return email

    def save(self):
        email = self.cleaned_data["email"]
        user = User.objects.create_user(
            username=email,
            email=email,
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"].strip(),
            last_name=self.cleaned_data["last_name"].strip(),
            is_active=False,
        )
        StudentProfile.objects.create(
            user=user,
            university=self.cleaned_data["university"].strip(),
            college_domain=email_domain(email),
            major=self.cleaned_data["major"].strip(),
            year=self.cleaned_data["year"],
            skills=self.cleaned_data["skills"].strip(),
            bio=self.cleaned_data["bio"].strip(),
        )
        return user


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="College email", widget=forms.TextInput(attrs={"autocomplete": "email"}))


class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ["message"]
        widgets = {
            "message": forms.TextInput(attrs={"placeholder": "Share an update, ask for help, or say hello..."})
        }


class StudySessionPostForm(forms.ModelForm):
    class Meta:
        model = StudySessionPost
        fields = ["focus_goal", "note"]
        widgets = {
            "focus_goal": forms.TextInput(attrs={"placeholder": "What are you studying right now?"}),
            "note": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional note, resource, or question"}),
        }


class HackathonPostForm(forms.ModelForm):
    class Meta:
        model = HackathonPost
        fields = ["post_type", "title", "event_date", "team_size", "skills_needed", "link", "description"]
        widgets = {
            "event_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Share the theme, rules, prizes, or team details."}),
            "skills_needed": forms.TextInput(attrs={"placeholder": "Example: Django, UI, pitch deck"}),
        }


class DoubtThreadForm(forms.ModelForm):
    class Meta:
        model = DoubtThread
        fields = ["subject", "title", "question"]
        widgets = {
            "question": forms.Textarea(attrs={"rows": 4, "placeholder": "Explain where you are stuck."}),
        }


class DoubtReplyForm(forms.ModelForm):
    class Meta:
        model = DoubtReply
        fields = ["answer"]
        widgets = {
            "answer": forms.Textarea(attrs={"rows": 3, "placeholder": "Write a helpful answer or hint."}),
        }


class NoteUploadForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ["subject", "title", "description", "file"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional summary, unit, or exam name."}),
        }


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "year"]

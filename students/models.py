import uuid

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class StudentProfile(models.Model):
    YEAR_CHOICES = [
        ("Foundation", "Foundation"),
        ("1st Year", "1st Year"),
        ("2nd Year", "2nd Year"),
        ("3rd Year", "3rd Year"),
        ("4th Year", "4th Year"),
        ("Postgraduate", "Postgraduate"),
        ("Research", "Research"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    university = models.CharField(max_length=120)
    college_domain = models.CharField(max_length=120, db_index=True)
    major = models.CharField(max_length=120, blank=True)
    year = models.CharField(max_length=30, choices=YEAR_CHOICES, blank=True)
    bio = models.TextField(blank=True)
    skills = models.CharField(max_length=180, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.college_domain})"

    @property
    def initials(self):
        name = self.user.get_full_name() or self.user.username
        parts = [part[0].upper() for part in name.split()[:2] if part]
        return "".join(parts) or self.user.email[:1].upper()

    @property
    def skill_list(self):
        return [skill.strip() for skill in self.skills.split(",") if skill.strip()]


class EmailVerification(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="email_verification")
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(default=timezone.now)
    verified_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Verification for {self.user.email}"

    @property
    def is_verified(self):
        return self.verified_at is not None


class Subject(models.Model):
    name = models.CharField(max_length=120, unique=True)
    year = models.CharField(max_length=30, choices=StudentProfile.YEAR_CHOICES, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["year", "name"]

    def __str__(self):
        return f"{self.name} ({self.year})" if self.year else self.name


class ChatMessage(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    college_domain = models.CharField(max_length=120, db_index=True)
    message = models.TextField(max_length=600)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username}: {self.message[:40]}"


class StudySessionPost(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    college_domain = models.CharField(max_length=120, db_index=True)
    focus_goal = models.CharField(max_length=180)
    note = models.TextField(max_length=600, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username}: {self.focus_goal}"


class HackathonPost(models.Model):
    POST_TYPES = [
        ("UPCOMING", "Upcoming hackathon"),
        ("TEAM", "Looking for teammates"),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE)
    college_domain = models.CharField(max_length=120, db_index=True)
    post_type = models.CharField(max_length=20, choices=POST_TYPES)
    title = models.CharField(max_length=160)
    event_date = models.DateField(blank=True, null=True)
    team_size = models.PositiveSmallIntegerField(blank=True, null=True)
    skills_needed = models.CharField(max_length=180, blank=True)
    link = models.URLField(blank=True)
    description = models.TextField(max_length=900)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class DoubtThread(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    college_domain = models.CharField(max_length=120, db_index=True)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, blank=True, null=True)
    title = models.CharField(max_length=160)
    question = models.TextField(max_length=1000)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class DoubtReply(models.Model):
    doubt = models.ForeignKey(DoubtThread, on_delete=models.CASCADE, related_name="replies")
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    answer = models.TextField(max_length=900)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Reply by {self.author.email}"


class Note(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    college_domain = models.CharField(max_length=120, db_index=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="notes")
    title = models.CharField(max_length=160)
    description = models.TextField(max_length=600, blank=True)
    file = models.FileField(upload_to="notes/")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

# Create your models here.

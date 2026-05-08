from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import ChatMessage, EmailVerification, HackathonPost, Note, StudentProfile, StudySessionPost, Subject


def create_student(email, first_name="Asha", domain_name="Northbridge University"):
    user = User.objects.create_user(
        username=email,
        email=email,
        password="strong-pass-123",
        first_name=first_name,
        last_name="Student",
    )
    StudentProfile.objects.create(
        user=user,
        university=domain_name,
        college_domain=email.split("@", 1)[1],
        major="Computer Science",
        year="2nd Year",
    )
    return user


class PeerConnectTests(TestCase):
    def test_signup_requires_college_email(self):
        response = self.client.post(
            reverse("signup"),
            {
                "first_name": "Asha",
                "last_name": "Student",
                "email": "asha@gmail.com",
                "university": "Northbridge University",
                "major": "Computer Science",
                "year": "2nd Year",
                "password": "strong-pass-123",
            },
        )

        self.assertContains(response, "Please use an official college email")
        self.assertEqual(User.objects.count(), 0)

    def test_directory_only_shows_same_email_domain(self):
        user = create_student("asha@northbridge.edu")
        create_student("mira@northbridge.edu", first_name="Mira")
        create_student("dev@southridge.edu", first_name="Dev", domain_name="Southridge University")

        self.client.login(username=user.email, password="strong-pass-123")
        response = self.client.get(reverse("directory"))

        self.assertContains(response, "Asha Student")
        self.assertContains(response, "Mira Student")
        self.assertNotContains(response, "Dev Student")

    def test_chat_and_study_posts_use_user_domain(self):
        user = create_student("asha@northbridge.edu")
        self.client.login(username=user.email, password="strong-pass-123")

        self.client.post(reverse("chat"), {"message": "Anyone studying databases?"})
        self.client.post(reverse("study"), {"focus_goal": "Finish DBMS notes", "note": "Chapter 4"})

        self.assertEqual(ChatMessage.objects.get().college_domain, "northbridge.edu")
        self.assertEqual(StudySessionPost.objects.get().college_domain, "northbridge.edu")

    def test_signup_creates_inactive_user_until_email_verification(self):
        self.client.post(
            reverse("signup"),
            {
                "first_name": "Asha",
                "last_name": "Student",
                "email": "new@northbridge.edu",
                "university": "Northbridge University",
                "major": "Computer Science",
                "year": "2nd Year",
                "password": "strong-pass-123",
            },
        )
        user = User.objects.get(email="new@northbridge.edu")
        verification = EmailVerification.objects.get(user=user)

        self.assertFalse(user.is_active)
        response = self.client.get(reverse("verify_email", args=[verification.token]))
        user.refresh_from_db()

        self.assertTrue(user.is_active)
        self.assertRedirects(response, reverse("directory"))

    def test_hackathon_doubt_and_note_pages_create_domain_scoped_content(self):
        subject = Subject.objects.create(name="Database Management Systems", year="2nd Year")
        user = create_student("asha@northbridge.edu")
        self.client.login(username=user.email, password="strong-pass-123")

        self.client.post(
            reverse("hackathons"),
            {
                "post_type": "TEAM",
                "title": "Need two teammates",
                "team_size": "4",
                "skills_needed": "Django, UI",
                "description": "Building a campus productivity app.",
            },
        )
        self.client.post(
            reverse("doubts"),
            {
                "subject": subject.id,
                "title": "Normalization doubt",
                "question": "How does 3NF differ from BCNF?",
            },
        )
        self.client.post(
            reverse("notes"),
            {
                "subject": subject.id,
                "title": "DBMS Unit 2",
                "description": "Normalization notes",
                "file": SimpleUploadedFile("dbms.txt", b"notes"),
            },
        )

        self.assertEqual(HackathonPost.objects.get().college_domain, "northbridge.edu")
        self.assertContains(self.client.get(reverse("doubts")), "Normalization doubt")
        self.assertEqual(Note.objects.get().subject, subject)

# Create your tests here.

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import EmailAuthenticationForm


urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("verification-sent/", views.verification_sent, name="verification_sent"),
    path("verify/<uuid:token>/", views.verify_email, name="verify_email"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="students/login.html",
            authentication_form=EmailAuthenticationForm,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("directory/", views.directory, name="directory"),
    path("chat/", views.chat, name="chat"),
    path("study/", views.study_session, name="study"),
    path("hackathons/", views.hackathons, name="hackathons"),
    path("doubts/", views.doubts, name="doubts"),
    path("notes/", views.notes, name="notes"),
    path("campus-admin/", views.campus_admin, name="campus_admin"),
]

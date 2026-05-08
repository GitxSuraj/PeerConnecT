from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import (
    ChatMessageForm,
    DoubtReplyForm,
    DoubtThreadForm,
    HackathonPostForm,
    NoteUploadForm,
    StudentSignUpForm,
    StudySessionPostForm,
    SubjectForm,
)
from .models import (
    ChatMessage,
    DoubtThread,
    EmailVerification,
    HackathonPost,
    Note,
    StudentProfile,
    StudySessionPost,
    Subject,
)


def send_verification_email(request, user):
    verification, _ = EmailVerification.objects.get_or_create(user=user)
    verify_url = request.build_absolute_uri(reverse("verify_email", args=[verification.token]))
    send_mail(
        "Verify your PeerConnecT email",
        f"Welcome to PeerConnecT.\n\nVerify your college email here:\n{verify_url}",
        None,
        [user.email],
        fail_silently=False,
    )
    request.session["latest_verification_url"] = verify_url


def home(request):
    if request.user.is_authenticated:
        return redirect("directory")
    return render(request, "students/home.html")


def signup(request):
    if request.user.is_authenticated:
        return redirect("directory")

    form = StudentSignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        EmailVerification.objects.create(user=user)
        send_verification_email(request, user)
        request.session["pending_verification_email"] = user.email
        messages.success(request, "Account created. Please verify your college email before logging in.")
        return redirect("verification_sent")
    return render(request, "students/signup.html", {"form": form})


def verification_sent(request):
    return render(
        request,
        "students/verification_sent.html",
        {
            "email": request.session.get("pending_verification_email"),
            "verification_url": request.session.get("latest_verification_url"),
        },
    )


def verify_email(request, token):
    verification = get_object_or_404(EmailVerification, token=token)
    verification.verified_at = timezone.now()
    verification.save(update_fields=["verified_at"])
    verification.user.is_active = True
    verification.user.save(update_fields=["is_active"])
    login(request, verification.user)
    messages.success(request, "Email verified. Welcome to PeerConnecT.")
    return redirect("directory")


def user_domain(request):
    return request.user.profile.college_domain


@login_required
def directory(request):
    query = request.GET.get("q", "").strip()
    domain = user_domain(request)
    students = StudentProfile.objects.select_related("user").filter(college_domain=domain)
    if query:
        students = students.filter(
            Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(major__icontains=query)
            | Q(skills__icontains=query)
        )
    students = students.order_by("user__first_name", "user__last_name")
    return render(
        request,
        "students/directory.html",
        {
            "students": students,
            "query": query,
            "domain": domain,
            "student_count": students.count(),
        },
    )


@login_required
def chat(request):
    domain = user_domain(request)
    form = ChatMessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        message = form.save(commit=False)
        message.author = request.user
        message.college_domain = domain
        message.save()
        return redirect("chat")

    messages_list = ChatMessage.objects.select_related("author", "author__profile").filter(college_domain=domain)[:30]
    return render(request, "students/chat.html", {"form": form, "messages_list": messages_list, "domain": domain})


@login_required
def study_session(request):
    domain = user_domain(request)
    form = StudySessionPostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.college_domain = domain
        post.save()
        return redirect("study")

    posts = StudySessionPost.objects.select_related("author", "author__profile").filter(college_domain=domain)[:20]
    active_students = StudentProfile.objects.filter(college_domain=domain).count()
    return render(
        request,
        "students/study.html",
        {
            "form": form,
            "posts": posts,
            "active_students": active_students,
            "domain": domain,
        },
    )


@login_required
def hackathons(request):
    domain = user_domain(request)
    form = HackathonPostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.college_domain = domain
        post.save()
        return redirect("hackathons")

    post_type = request.GET.get("type", "").strip()
    posts = HackathonPost.objects.select_related("author", "author__profile").filter(college_domain=domain)
    if post_type:
        posts = posts.filter(post_type=post_type)
    return render(
        request,
        "students/hackathons.html",
        {"form": form, "posts": posts, "domain": domain, "post_type": post_type},
    )


@login_required
def doubts(request):
    domain = user_domain(request)
    doubt_form = DoubtThreadForm()
    reply_form = DoubtReplyForm()
    subject_id = request.GET.get("subject", "").strip()
    threads = DoubtThread.objects.select_related("author", "author__profile", "subject").prefetch_related(
        "replies", "replies__author", "replies__author__profile"
    ).filter(college_domain=domain)
    if subject_id:
        threads = threads.filter(subject_id=subject_id)

    if request.method == "POST" and "question" in request.POST:
        doubt_form = DoubtThreadForm(request.POST)
        if doubt_form.is_valid():
            doubt = doubt_form.save(commit=False)
            doubt.author = request.user
            doubt.college_domain = domain
            doubt.save()
            return redirect("doubts")

    if request.method == "POST" and "answer" in request.POST:
        reply_form = DoubtReplyForm(request.POST)
        doubt = get_object_or_404(DoubtThread, id=request.POST.get("doubt_id"), college_domain=domain)
        if reply_form.is_valid():
            reply = reply_form.save(commit=False)
            reply.author = request.user
            reply.doubt = doubt
            reply.save()
            return redirect("doubts")

    return render(
        request,
        "students/doubts.html",
        {
            "doubt_form": doubt_form,
            "reply_form": reply_form,
            "threads": threads,
            "subjects": Subject.objects.all(),
            "selected_subject": subject_id,
            "domain": domain,
        },
    )


@login_required
def notes(request):
    domain = user_domain(request)
    form = NoteUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        note = form.save(commit=False)
        note.author = request.user
        note.college_domain = domain
        note.save()
        return redirect("notes")

    query = request.GET.get("q", "").strip()
    subject_id = request.GET.get("subject", "").strip()
    year = request.GET.get("year", "").strip()
    notes_list = Note.objects.select_related("author", "author__profile", "subject").filter(college_domain=domain)
    if query:
        notes_list = notes_list.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if subject_id:
        notes_list = notes_list.filter(subject_id=subject_id)
    if year:
        notes_list = notes_list.filter(subject__year=year)

    return render(
        request,
        "students/notes.html",
        {
            "form": form,
            "notes": notes_list,
            "subjects": Subject.objects.all(),
            "year_choices": StudentProfile.YEAR_CHOICES,
            "query": query,
            "selected_subject": subject_id,
            "selected_year": year,
            "domain": domain,
        },
    )


@staff_member_required
def campus_admin(request):
    subject_form = SubjectForm(request.POST or None)
    if request.method == "POST" and subject_form.is_valid():
        subject_form.save()
        messages.success(request, "Subject added to the list.")
        return redirect("campus_admin")

    profiles = StudentProfile.objects.select_related("user").order_by("year", "user__first_name")
    year_groups = []
    for value, label in StudentProfile.YEAR_CHOICES:
        year_groups.append((label, profiles.filter(year=value)))
    year_groups.append(("Not selected", profiles.filter(year="")))

    return render(
        request,
        "students/campus_admin.html",
        {
            "subject_form": subject_form,
            "subjects": Subject.objects.all(),
            "year_groups": year_groups,
            "user_count": User.objects.count(),
            "note_count": Note.objects.count(),
            "hackathon_count": HackathonPost.objects.count(),
            "doubt_count": DoubtThread.objects.count(),
        },
    )

# Create your views here.

from django.contrib import admin

from .models import (
    ChatMessage,
    DoubtReply,
    DoubtThread,
    EmailVerification,
    HackathonPost,
    Note,
    StudentProfile,
    StudySessionPost,
    Subject,
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "university", "college_domain", "major", "year", "created_at")
    search_fields = ("user__first_name", "user__last_name", "user__email", "university", "college_domain")
    list_filter = ("college_domain", "year")


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("author", "college_domain", "created_at")
    search_fields = ("message", "author__email")
    list_filter = ("college_domain",)


@admin.register(StudySessionPost)
class StudySessionPostAdmin(admin.ModelAdmin):
    list_display = ("author", "college_domain", "focus_goal", "created_at")
    search_fields = ("focus_goal", "note", "author__email")
    list_filter = ("college_domain",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "year", "created_at")
    search_fields = ("name",)
    list_filter = ("year",)


@admin.register(HackathonPost)
class HackathonPostAdmin(admin.ModelAdmin):
    list_display = ("title", "post_type", "college_domain", "event_date", "author", "created_at")
    search_fields = ("title", "description", "skills_needed", "author__email")
    list_filter = ("post_type", "college_domain", "event_date")


class DoubtReplyInline(admin.TabularInline):
    model = DoubtReply
    extra = 0


@admin.register(DoubtThread)
class DoubtThreadAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "college_domain", "author", "created_at")
    search_fields = ("title", "question", "author__email")
    list_filter = ("subject", "college_domain")
    inlines = [DoubtReplyInline]


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "college_domain", "author", "created_at")
    search_fields = ("title", "description", "author__email")
    list_filter = ("subject", "college_domain")


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "created_at", "verified_at")
    search_fields = ("user__email",)
    readonly_fields = ("token", "created_at", "verified_at")

from django.contrib import admin, messages
from .models import Application, InterviewRound
from django.db import transaction


# Register your models here.

admin.site.register(InterviewRound)

ALLOWED_TO_REJECT = [
    Application.Status.APPLIED,
    Application.Status.INTERVIEW,
    Application.Status.SCREENING,
]


class InterviewRoundInline(admin.TabularInline):
    model = InterviewRound
    extra = 1

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):

    list_display = ("job_title", "company", "owner", "status", "source", "applied_date")
    list_filter = ("status", "source", "company")
    search_fields = ("job_title", "company__name", "owner__email")
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Job Information", {
            "fields":("job_title", "company", "owner", "job_link")
        }),
        ("Application Details", {
            "fields": ("source", "status", "applied_date")
        }),
        ("Salary Information", {
            "fields": ("salary_min", "salary_max")
        }),
        ("System Information",{
            "fields": ("created_at", "updated_at")
        })
    )
    inlines = [InterviewRoundInline]
    actions = ["mark_as_rejected"]


    @admin.action(description="Mark selected applications as rejected.")
    def mark_as_rejected(self, request, queryset):

        with transaction.atomic():

            updated_count = 0
            skipped_count = 0

            for app in queryset:

                if app.status in ALLOWED_TO_REJECT:

                    app.status = Application.Status.REJECTED

                    app.save(update_fields=["status", "updated_at"])

                    updated_count += 1
                else:
                    skipped_count += 1


        if updated_count:
            self.message_user(
                request,
                f"{updated_count} application(s) marked as rejected.",
                level=messages.SUCCESS,
            )

        if skipped_count:
            self.message_user(
                request,
                f"{skipped_count} application(s) skipped due to invalid status transition.",
                level=messages.WARNING,
            )









    



from datetime import timedelta
from django.db.models import (
    Avg,
    Count,
    DateTimeField,
    DurationField,
    ExpressionWrapper,
    F,
    OuterRef,
    Q,
    Subquery,
)
from django.db.models.functions import Cast, TruncWeek
from django.utils import timezone
from .models import Application, InterviewRound



def get_user_applications(user):
    """Base queryset scoping all statistics to the requesting user."""
    return Application.objects.filter(owner=user)


def get_status_counts(user):
    """Return counts for all seven statuses defined on Application.Status."""
    counts = {status.value: 0 for status in Application.Status}

    rows = (
        get_user_applications(user)
        .values("status")
        .annotate(total=Count("id"))
    )

    for row in rows:
        status = row["status"]
        if status in counts:
            counts[status] = row["total"]

    return counts


def interview_to_offer_ratio(user):
    """Calculate numeric interview-to-offer conversion ratio rounded to 2 decimal places.
    Applications that reached interview and later became rejected are excluded"""
    stats = get_user_applications(user).aggregate(
        reached_interview=Count(
            "id",
            filter=Q(status__in=[Application.Status.INTERVIEW, Application.Status.OFFER]),
        ),
        offers=Count(
            "id",
            filter=Q(status=Application.Status.OFFER),
        ),
    )

    reached_interview = stats["reached_interview"]
    if reached_interview == 0:
        return None

    return round((stats["offers"] / reached_interview) * 100, 2)






def average_days_application_to_first_interview(user):
    first_interview_subquery = (
        InterviewRound.objects.filter(application=OuterRef("pk"))
        .order_by("scheduled_at")
        .values("scheduled_at")[:1]
    )

    result = (
        get_user_applications(user)
        .filter(applied_date__isnull=False)
        .annotate(first_interview_at=Subquery(first_interview_subquery))
        .filter(first_interview_at__isnull=False)
        .annotate(
            waiting_duration=ExpressionWrapper(
                F("first_interview_at") - Cast("applied_date", output_field=DateTimeField()),
                output_field=DurationField(),
            )
        )
        .aggregate(avg_duration=Avg("waiting_duration"))
    )

    avg_duration = result["avg_duration"]
    if avg_duration is None:
        return None

    return round(avg_duration.total_seconds() / 86400, 2)



def applications_last_eight_weeks(user):
    """Return weekly application counts for the last 8 calendar weeks in chronological order."""
    today = timezone.now().date()
    current_week_start = today - timedelta(days=today.weekday())
    eight_weeks_ago = current_week_start - timedelta(weeks=7)

    weekly_rows = (
        get_user_applications(user)
        .filter(created_at__date__gte=eight_weeks_ago)
        .annotate(week=TruncWeek("created_at"))
        .values("week")
        .annotate(count=Count("id"))
    )

    counts_by_week = {
        row["week"].date(): row["count"]
        for row in weekly_rows
        if row["week"] is not None
    }

    result = []
    for i in range(7, -1, -1):
        week_start = current_week_start - timedelta(weeks=i)
        result.append(
            {
                "week_start": week_start.isoformat(),
                "count": counts_by_week.get(week_start, 0),
            }
        )

    return result


def get_dashboard_stats(user):
    """Aggregate all user-scoped dashboard statistics."""
    return {
        "status_counts": get_status_counts(user),
        "interview_to_offer_ratio": interview_to_offer_ratio(user),
        "avg_days_to_first_interview": average_days_application_to_first_interview(user),
        "weekly_applications": applications_last_eight_weeks(user),
    }

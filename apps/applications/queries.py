from apps.applications.models import Application


def list_applications():
    """Return all applications without prefetching related objects (unoptimized)."""
    return Application.objects.all()


def list_applications_optimized():
    """Return all applications with their related company joined in a single SQL query."""
    return Application.objects.select_related("company")

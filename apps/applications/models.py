from django.db import models
from django.conf import settings
from apps.companies.models import Company

# Create your models here.

class Application(models.Model):

    class Source(models.TextChoices):
        LINKEDIN = "linkedin", "Linkedin"
        NAUKRI = "naukri", "Naukri"
        REFERRAL = "referral", "Referral"
        COMPANY_SITE = "company_site", "Company Site"
        OTHER = "other", "Other"

    class Status(models.TextChoices):

        WISHLIST = "wishlist", "Wishlist"
        APPLIED = "applied", "Applied"
        SCREENING = "screening", "Screening"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"


    owner = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='applications')

    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name='applications')

    job_title = models.CharField(max_length=250)

    job_link = models.URLField(blank=True)

    source = models.CharField(max_length=25, choices=Source.choices, default=Source.OTHER)

    status = models.CharField(max_length=25,choices=Status.choices,default=Status.WISHLIST)

    salary_min = models.DecimalField(null=True,blank=True, max_digits=6, decimal_places=2)

    salary_max = models.DecimalField(null=True,blank=True,max_digits=6, decimal_places=2)

    applied_date = models.DateField(null=True,blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    

    def __str__(self):
        return f"{self.job_title} at {self.company}"

    class Meta:

        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(salary_min__isnull=True)
                    | models.Q(salary_max__isnull=True)
                    | models.Q(salary_max__gte=models.F("salary_min"))
                ),
                name="salary_max_gte_salary_min",
            ),
        ]

        indexes = [
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["applied_date"]),
        ]

class InterviewRound(models.Model):

    class Types(models.TextChoices):

        HR = "hr", "HR"
        TECHNICAL = "technical", "Technical"
        MANAGERIAL = "managerial", "Managerial"
        SYSTEM_DESIGN = "system_design", "System Design"
        ASSIGNMENT = "assignment", "Assignment"
        OTHER = "other", "Other"

    class Result(models.TextChoices):

        PENDING = "pending", "Pending"
        PASSED = "passed", "Passed"
        FAILED = "failed", "Failed"


    application = models.ForeignKey(Application,on_delete=models.CASCADE, related_name="rounds")

    round_type = models.CharField(max_length=25,choices=Types.choices)

    scheduled_at = models.DateTimeField()

    result = models.CharField(max_length=20, choices=Result.choices)

    notes = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_round_type_display()} - {self.application.job_title}"

    






















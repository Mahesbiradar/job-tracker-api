#apps.applications.forms.py
from django import forms
from django.core.exceptions import ValidationError
from .models import Application
from django.utils import timezone

class ApplicationForm(forms.ModelForm):

    class Meta:

        model = Application

        fields = [
            "company",
            "job_title",
            "job_link",
            "source",
            "status",
            "salary_min",
            "salary_max",
            "applied_date",
        ]


    def clean_salary_min(self):

        value = self.cleaned_data.get("salary_min")

        if value is not None and value < 0:

            raise ValidationError("The salary_min cannot be Negative.")

        return value

    def clean(self):

        today = timezone.localdate()

        cleaned_data = super().clean()

        minimum = self.cleaned_data.get("salary_min")

        maximum = self.cleaned_data.get("salary_max")

        date = self.cleaned_data.get("applied_date")

        status = self.cleaned_data.get("status")

        if status and status != Application.Status.WISHLIST and date is None:

            self.add_error("applied_date","Applied date is required unless status is wishlist")

        if date is not None and date > today:
            self.add_error("applied_date","The applied_date cannot be in the future.")

        if minimum is not None and maximum is not None:

            if maximum < minimum:

                self.add_error("salary_max", "Salary maximum cannot be below salary minimum.")

        return self.cleaned_data
    
from .models import Application, InterviewRound
from django.db import transaction



def create_application_and_interview_rounds(application_data,rounds_data = None):


    with transaction.atomic():

        application = Application.objects.create(**application_data)

        for round_data in (rounds_data or []):

            InterviewRound.objects.create(application=application,**round_data)

        return application



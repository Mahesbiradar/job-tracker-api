from django.shortcuts import get_object_or_404
from .models import Company
from django.views.decorators.http import require_GET
from django.http import JsonResponse


# Create your views here.


@require_GET
def company_list(request):

    if not request.user.is_authenticated:
        return JsonResponse({
            "detail":"Authentication credentials were not provided."},status = 401
            )

    companies = Company.objects.filter(owner = request.user).values("id", "name", "industry")

    return JsonResponse({
        "companies": list(companies)
    })

@require_GET
def company_detail(request,company_id):

    if not request.user.is_authenticated:
        return JsonResponse({
            "detail":"Authentication credentials were not provided."},status = 401
            )

    company = get_object_or_404(Company, id=company_id, owner=request.user)

    return JsonResponse({
        "id": company.id,
        "name": company.name
    })






    


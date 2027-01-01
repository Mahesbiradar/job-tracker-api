
from .models import Company
from django.http import JsonResponse
from django.views import View
from django.views.generic import DetailView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.decorators.http import require_GET
from django.shortcuts import get_object_or_404


# Create your views here.

# ==================================
# Function-Based Views (S11)
# ==================================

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



# ==================================
# Class-Based Views (S12)
# ==================================



class JsonLoginRequiredMixin(LoginRequiredMixin):
    def handle_no_permission(self):
        return JsonResponse(
            {"detail": "Authentication credentials were not provided."},
            status=401,
        )


class CompanyListView(JsonLoginRequiredMixin, ListView):

    model = Company

    def get_queryset(self):
        return Company.objects.filter(
            owner=self.request.user
        ).values("id", "name", "industry")

    def render_to_response(self, context, **response_kwargs):
        data = {
            "companies": list(self.object_list)
        }
        return JsonResponse(data, **response_kwargs)



class CompanyDetailView(JsonLoginRequiredMixin, DetailView):

    model = Company

    pk_url_kwarg = "company_id"

    def get_queryset(self):
        return Company.objects.filter(
            owner=self.request.user
        )
    def render_to_response(self, context, **response_kwargs):
        company = self.object
        data = {
            "id": company.id,
            "name": company.name
        }
        return JsonResponse(data, **response_kwargs)





    


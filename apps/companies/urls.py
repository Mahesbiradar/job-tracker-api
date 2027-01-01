#apps/companies/urls.py
from django.urls import path
from .views import CompanyListView, CompanyDetailView
# from .views import company_list, company_detail # Import for FBV 


app_name = "companies"
urlpatterns = [
    # FBV implementation (S11)
    # path("", company_list, name="company_list"),
    # path("<int:company_id>/", company_detail, name="company-detail"),

     # CBV implementation (S12)
    path("", CompanyListView.as_view(), name="company_list"),
    path("<int:company_id>/", CompanyDetailView.as_view(), name="company-detail")
]


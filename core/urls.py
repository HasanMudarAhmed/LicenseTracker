from django.urls import path
from . import views

urlpatterns = [
    path("licenses/new/", views.license_create, name="license_create"),
    path("licenses/", views.license_list, name="license_list"),
    path("licenses/<int:pk>/update/", views.license_update, name="license_update"),  # <- NEW
]
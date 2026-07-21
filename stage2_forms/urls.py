from django.urls import path

from . import views

app_name = "stage2_forms"

urlpatterns = [
    path("", views.index, name="index"),
]

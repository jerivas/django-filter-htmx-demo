from django.urls import path

from . import views

app_name = "stage3_filters"

urlpatterns = [
    path("", views.index, name="index"),
]

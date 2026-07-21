from django.urls import path

from . import views

app_name = "stage0_clientside"

urlpatterns = [
    path("", views.index, name="index"),
]

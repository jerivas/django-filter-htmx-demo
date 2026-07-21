from django.urls import path

from . import views

app_name = "stage1_raw"

urlpatterns = [
    path("", views.index, name="index"),
]

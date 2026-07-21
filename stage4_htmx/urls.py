from django.urls import path

from . import views

app_name = "stage4_htmx"

urlpatterns = [
    path("", views.index, name="index"),
]

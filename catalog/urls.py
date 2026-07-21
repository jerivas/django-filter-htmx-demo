from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.product_list, name="products"),
    path("raw/", views.product_list_raw, name="products_raw"),
]

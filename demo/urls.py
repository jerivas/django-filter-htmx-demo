from django.urls import path

from .views import home, stage0, stage1, stage2, stage3, stage4

app_name = "demo"

urlpatterns = [
    path("", home.index, name="home"),
    path("stage0/", stage0.index, name="stage0"),
    path("stage1/", stage1.index, name="stage1"),
    path("stage2/", stage2.index, name="stage2"),
    path("stage3/", stage3.index, name="stage3"),
    path("stage4/", stage4.index, name="stage4"),
]

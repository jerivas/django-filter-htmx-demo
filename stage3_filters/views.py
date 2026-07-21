from django.shortcuts import render

from catalog.models import Product

from .filters import ProductFilter


def index(request):
    """
    Stage 3: instantiate the FilterSet with request.GET + the base queryset.
    `f.qs` is the filtered result and `f.form` is the bound form to render.
    The hand-written filter() method from Stage 2 is gone.
    """
    f = ProductFilter(request.GET, queryset=Product.objects.select_related("category"))
    return render(request, "stage3_filters/index.html", {"filter": f})

from django.shortcuts import render

from catalog.models import Product

from .forms import ProductFilterForm


def index(request):
    """
    Stage 2: bind a Form to request.GET. Compare with Stage 1 — no manual
    coercion, no allow-list, no per-control context. The bound form validates
    the input and re-renders itself with the user's choices already filled in.
    """
    form = ProductFilterForm(request.GET or None)
    products = Product.objects.select_related("category")
    if form.is_valid():
        products = form.filter(products)
    return render(
        request,
        "stage2_forms/index.html",
        {"form": form, "products": products},
    )

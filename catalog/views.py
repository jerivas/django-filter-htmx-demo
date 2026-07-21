from django.shortcuts import render

from .filters import ProductFilter
from .forms import ProductFilterForm
from .models import Product


def product_list_raw(request):
    """
    The hand-rolled version. Bind a plain Form to request.GET, validate, and
    let the form build the queryset. Note there is *no* HTMX here yet and no
    special state-keeping code — the bound form re-fills every widget itself.
    """
    form = ProductFilterForm(request.GET or None)
    products = Product.objects.select_related("category")
    if form.is_valid():
        products = form.filter(products)
    return render(
        request,
        "catalog/product_list_raw.html",
        {"form": form, "products": products},
    )


def product_list(request):
    """
    The real version: django-filter builds the queryset, django-htmx tells us
    whether to return the whole page or just the grid.

    The ONLY difference between an HTMX request and a full-page load is which
    template fragment we render. All the filtering logic is identical and lives
    server-side — exactly what we get "for free" from the form/GET approach.
    """
    f = ProductFilter(
        request.GET,
        queryset=Product.objects.select_related("category"),
    )

    # Django 6.0 template partials: "template.html#grid" renders just the
    # {% partialdef grid %} block, so HTMX swaps receive only the markup that
    # actually changed instead of the whole document.
    template = "catalog/product_list.html"
    if request.htmx:
        template += "#grid"

    return render(request, template, {"filter": f})

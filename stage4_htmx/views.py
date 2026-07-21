from django.shortcuts import render

from catalog.models import Product

from .filters import ProductFilter


def index(request):
    """
    Stage 4: the filtering code is byte-for-byte Stage 3. The ONLY addition is
    the two lines below — on an HTMX request we render just the "#grid" template
    partial instead of the whole page, so a keystroke ships ~2.5 KB, not ~19 KB.
    """
    f = ProductFilter(request.GET, queryset=Product.objects.select_related("category"))

    template = "stage4_htmx/index.html"
    if request.htmx:  # set by django_htmx.middleware.HtmxMiddleware
        template += "#grid"  # Django 6.0 template partials

    return render(request, template, {"filter": f})

from django.shortcuts import render

from demo.models import Category, Product


def index(request):
    """Send every product; the template's JavaScript does the filtering.
    No querystring, no server logic — the later stages move both to the server."""
    return render(
        request,
        "demo/stage0.html",
        {
            "products": Product.objects.select_related("category"),
            "categories": Category.objects.all(),
        },
    )

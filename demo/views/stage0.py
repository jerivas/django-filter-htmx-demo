from django.shortcuts import render

from demo.models import Category, Product


def index(request):
    """
    Stage 0: filter in the browser.

    We send every product to the page and let a little JavaScript hide and
    reorder them (see the template). That's a natural first instinct and works
    well for small, static lists. The later stages move the work to the server;
    compare them to see what that buys you — shareable/bookmarkable URLs, a
    working back button, and not having to load every row up front.
    """
    return render(
        request,
        "demo/stage0.html",
        {
            "products": Product.objects.select_related("category"),
            "categories": Category.objects.all(),
        },
    )

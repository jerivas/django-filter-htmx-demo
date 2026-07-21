from django.shortcuts import render

from catalog.models import Category, Product


def index(request):
    """
    The tempting anti-pattern: send *every* product to the browser and let
    JavaScript do the filtering/sorting. No querystring, no server logic.

    It "works" in a demo — and that's the trap. See the template for why it
    falls apart the moment you want to share a link, use the back button, or
    handle more products than fit in one page.
    """
    return render(
        request,
        "stage0_clientside/index.html",
        {
            "products": Product.objects.select_related("category"),
            "categories": Category.objects.all(),
        },
    )

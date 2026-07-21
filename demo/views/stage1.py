from django.shortcuts import render

from demo.models import Category, Product

# ?sort= goes straight into .order_by(), so we need our own allow-list.
ALLOWED_SORTS = {"name", "-name", "price", "-price", "-rating"}


def index(request):
    """No form: read request.GET and build the queryset by hand.

    Works, and the URL holds the state — but note the manual labour: coercing
    ids, guarding ?sort=, and handing every value back so the template can keep
    the controls ticked. Nothing is validated (/stage1/?categories=abc 500s)."""
    products = Product.objects.select_related("category")

    q = request.GET.get("q", "").strip()
    if q:
        products = products.filter(name__icontains=q)

    # getlist() because a checkbox group submits the same key many times.
    selected_cats = [c for c in request.GET.getlist("categories") if c.isdigit()]
    if selected_cats:
        products = products.filter(category_id__in=selected_cats)

    in_stock = request.GET.get("in_stock") == "on"
    if in_stock:
        products = products.filter(in_stock=True)

    sort = request.GET.get("sort", "name")
    if sort not in ALLOWED_SORTS:
        sort = "name"
    products = products.order_by(sort)

    return render(
        request,
        "demo/stage1.html",
        {
            "products": products,
            "categories": Category.objects.all(),
            # Handed back purely so the template can re-check / re-select.
            "q": q,
            "selected_cats": [int(c) for c in selected_cats],
            "in_stock": in_stock,
            "sort": sort,
        },
    )

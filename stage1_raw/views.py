from django.shortcuts import render

from catalog.models import Category, Product

# We must keep an allow-list by hand: whatever lands in ?sort= goes straight
# into .order_by(), so an unlisted value would be an error (or worse).
ALLOWED_SORTS = {"name", "-name", "price", "-price", "-rating"}


def index(request):
    """
    Stage 1: no Django form. Pull raw strings out of request.GET and build the
    queryset by hand.

    It works, but notice everything we have to do manually — and everything the
    template has to do to keep the controls "sticky" (see index.html):

      * coerce the category ids to ints ourselves (and hope they're numeric);
      * maintain our own allow-list so ?sort= can't inject anything;
      * pass every raw value back to the template so the inputs remember it;
      * there is NO validation — try /stage1/?categories=abc and it 500s.
    """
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
        "stage1_raw/index.html",
        {
            "products": products,
            "categories": Category.objects.all(),
            # Hand these back purely so the template can re-check / re-select.
            "q": q,
            "selected_cats": [int(c) for c in selected_cats],
            "in_stock": in_stock,
            "sort": sort,
        },
    )

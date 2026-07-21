from django.shortcuts import render

from demo.models import Category, Product

# Whatever lands in ?sort= goes straight into .order_by(), so we keep our own
# allow-list of permitted values.
ALLOWED_SORTS = {"name", "-name", "price", "-price", "-rating"}


def index(request):
    """
    Stage 1: no Django form. Pull raw strings out of request.GET and build the
    queryset by hand.

    It works, and the URL now holds the state (shareable!). But notice how much
    we do manually — and how much the template does to keep the controls sticky:

      * coerce the category ids to ints ourselves (and hope they're numeric);
      * maintain the allow-list above so ?sort= can't inject anything;
      * pass every raw value back so the inputs can remember it;
      * there is NO validation — /stage1/?categories=abc raises a 500.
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

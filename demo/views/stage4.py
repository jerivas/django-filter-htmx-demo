import django_filters as df
from django import forms
from django.shortcuts import render

from demo.models import Category, Product


class ProductFilter(df.FilterSet):
    """Identical to Stage 3 — HTMX changes the *delivery*, not the filtering."""

    q = df.CharFilter(field_name="name", lookup_expr="icontains", label="Search")
    categories = df.ModelMultipleChoiceFilter(
        field_name="category",
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple,
    )
    in_stock = df.BooleanFilter(
        widget=forms.CheckboxInput, method="filter_in_stock", label="In stock only"
    )
    sort = df.OrderingFilter(
        fields=(("name", "name"), ("price", "price"), ("rating", "rating")),
        field_labels={"name": "Name", "price": "Price", "rating": "Rating"},
        label="Sort by",
    )

    class Meta:
        model = Product
        fields = ["q", "categories", "in_stock", "sort"]

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(in_stock=True) if value else queryset


def index(request):
    """
    The filtering code is byte-for-byte Stage 3. The ONLY addition is the two
    lines below: on an HTMX request we render just the "#grid" template partial
    instead of the whole page, so a keystroke ships ~2.5 KB, not ~8 KB.
    """
    f = ProductFilter(request.GET, queryset=Product.objects.select_related("category"))

    template = "demo/stage4.html"
    if request.htmx:  # set by django_htmx.middleware.HtmxMiddleware
        template += "#grid"  # Django 6.0 template partials

    return render(request, template, {"filter": f})

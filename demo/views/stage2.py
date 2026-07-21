from django import forms
from django.shortcuts import render

from demo.models import Category, Product

SORT_CHOICES = [
    ("name", "Name (A–Z)"),
    ("-name", "Name (Z–A)"),
    ("price", "Price (low → high)"),
    ("-price", "Price (high → low)"),
    ("-rating", "Top rated"),
]


class ProductFilterForm(forms.Form):
    """Stage 1's manual work, declared once. The fields render themselves, stay
    sticky when bound to request.GET, and validate input (bogus id/sort -> a
    form error, not a 500). filter() is the single source of truth for the qs."""

    q = forms.CharField(
        required=False,
        label="Search",
        widget=forms.TextInput(attrs={"type": "search", "placeholder": "Search products…"}),
    )
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES, label="Sort by")
    in_stock = forms.BooleanField(required=False, label="In stock only")

    def filter(self, queryset):
        cd = self.cleaned_data
        if cd.get("q"):
            queryset = queryset.filter(name__icontains=cd["q"])
        if cd.get("categories"):
            queryset = queryset.filter(category__in=cd["categories"])
        if cd.get("in_stock"):
            queryset = queryset.filter(in_stock=True)
        return queryset.order_by(cd.get("sort") or "name")


def index(request):
    """Bind to request.GET, validate, filter. Compare with Stage 1's view."""
    form = ProductFilterForm(request.GET or None)
    products = Product.objects.select_related("category")
    if form.is_valid():
        products = form.filter(products)
    return render(request, "demo/stage2.html", {"form": form, "products": products})

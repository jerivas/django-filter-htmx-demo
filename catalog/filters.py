"""
The django-filter version — the same idea as catalog/forms.py, formalized.

A FilterSet *is* a form under the hood (`filterset.form` is a real
django.forms.Form bound to request.GET). Each Filter declares one field +
one queryset lookup, so we no longer hand-write the `if cd.get(...)` chain.
"""

import django_filters as df
from django import forms

from .models import Category, Product


class ProductFilter(df.FilterSet):
    # Text search -> case-insensitive contains on name.
    q = df.CharFilter(field_name="name", lookup_expr="icontains", label="Search")

    # Checkboxes -> category__in. Swapping the widget is all it takes to turn
    # the default multi-select into a checkbox list.
    categories = df.ModelMultipleChoiceFilter(
        field_name="category",
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple,
    )

    # A single checkbox. We use a custom method so that an *unticked* box means
    # "no filter" (show everything) rather than "in_stock = False". This mirrors
    # the hand-rolled ProductFilterForm.filter() exactly.
    in_stock = df.BooleanFilter(
        widget=forms.CheckboxInput, method="filter_in_stock", label="In stock only"
    )

    # Sorting is a first-class Filter. `fields` maps the public value
    # (?sort=price) to the real ORM field and auto-generates the descending
    # variants (-price). Its ChoiceField validation means only these values
    # ever reach .order_by().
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

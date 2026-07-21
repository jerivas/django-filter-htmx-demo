"""
The hand-rolled version.

This is the whole point of the demo: a filter is *just a form bound to
request.GET*. Django validates it, cleans it, and — because the form is
bound — re-renders every widget with the user's current selection already
filled in. You write zero JavaScript and zero "keep the checkbox ticked"
plumbing.

`catalog/filters.py` does exactly the same thing with django-filter and less
code. Read this file first so the library feels like a shortcut, not magic.
"""

from django import forms

from .models import Category

SORT_CHOICES = [
    ("name", "Name (A–Z)"),
    ("-name", "Name (Z–A)"),
    ("price", "Price (low → high)"),
    ("-price", "Price (high → low)"),
    ("-rating", "Top rated"),
]


class ProductFilterForm(forms.Form):
    # A plain text box. `required=False` because an empty filter is valid —
    # it just means "don't filter on this".
    q = forms.CharField(
        required=False,
        label="Search",
        widget=forms.TextInput(attrs={"placeholder": "Search products…"}),
    )

    # Checkboxes, for free. ModelMultipleChoiceField validates that every
    # submitted id is a real Category, so ?categories=999 becomes a form
    # error instead of a broken query.
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    # A single checkbox. Present in GET => True, absent => False.
    in_stock = forms.BooleanField(required=False, label="In stock only")

    # A dropdown whose values are exactly what we hand to .order_by().
    # ChoiceField rejects anything not in SORT_CHOICES, so a hostile
    # ?sort=password can never reach the ORM.
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES)

    def filter(self, queryset):
        """Turn cleaned form data into a filtered, ordered queryset."""
        cd = self.cleaned_data
        if cd.get("q"):
            queryset = queryset.filter(name__icontains=cd["q"])
        if cd.get("categories"):
            queryset = queryset.filter(category__in=cd["categories"])
        if cd.get("in_stock"):
            queryset = queryset.filter(in_stock=True)
        return queryset.order_by(cd.get("sort") or "name")

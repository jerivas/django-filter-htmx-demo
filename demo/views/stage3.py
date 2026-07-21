import django_filters as df
from django import forms
from django.shortcuts import render

from demo.models import Category, Product


class ProductFilter(df.FilterSet):
    """
    The same idea as Stage 2's form, but each control and its queryset lookup
    are declared together on one line. `self.form` is still a real bound Django
    form (so the template is unchanged from Stage 2); `self.qs` is the filtered
    queryset (so the view no longer needs a hand-written filter() method).
    """

    q = df.CharFilter(field_name="name", lookup_expr="icontains", label="Search")
    categories = df.ModelMultipleChoiceFilter(
        field_name="category",
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple,
    )
    # Custom method so an unticked box means "no filter", not "in_stock=False".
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
    """Instantiate the FilterSet with request.GET; f.qs is the result, f.form the controls."""
    f = ProductFilter(request.GET, queryset=Product.objects.select_related("category"))
    return render(request, "demo/stage3.html", {"filter": f})

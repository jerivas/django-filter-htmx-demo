# Filterable product catalog: Django forms → django-filter → HTMX

A tiny, runnable demo that teaches **good server-side filtering first** and adds
HTMX *last* as a thin enhancement. The whole point:

> A filter is just a **`Form` bound to `request.GET`** instead of `request.POST`.
> Django validates it, cleans it, builds the queryset, and re-renders the form
> with the user's selections already filled in — **for free**. HTMX doesn't
> filter anything; it just swaps the results HTML so the page doesn't reload.

If you catch yourself writing JavaScript that loops over products and hides
DOM nodes, you're re-implementing Django's form + ORM layer in the browser,
badly. This repo shows the batteries-included path instead: **searching (text
box), filtering (checkboxes), and sorting (dropdown)** over a grid of products.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # 54 fake products across 6 categories
python manage.py runserver
```

- <http://127.0.0.1:8000/> — the real version (django-filter + HTMX + Django 6 partials)
- <http://127.0.0.1:8000/raw/> — the same page, hand-rolled with a plain `forms.Form`

Both pages support the same URLs: `?q=monitor&categories=3&in_stock=on&sort=-price`.
Try one, then **turn JavaScript off in your browser and try it again** — it still
works. That's the lesson.

## The progression (read the code in this order)

### Part 1 — Hand-rolled, so you see what's really happening

Files: [`catalog/forms.py`](catalog/forms.py), `product_list_raw` in
[`catalog/views.py`](catalog/views.py), and
[`templates/catalog/product_list_raw.html`](catalog/templates/catalog/product_list_raw.html).

The form is an ordinary `forms.Form` — no models, no HTMX:

```python
class ProductFilterForm(forms.Form):
    q = forms.CharField(required=False)                       # search box
    categories = forms.ModelMultipleChoiceField(              # checkboxes
        queryset=Category.objects.all(), required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    in_stock = forms.BooleanField(required=False)             # single checkbox
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES)  # dropdown
```

The view binds it to `request.GET` and lets the form build the queryset:

```python
def product_list_raw(request):
    form = ProductFilterForm(request.GET or None)
    products = Product.objects.select_related("category")
    if form.is_valid():
        products = form.filter(products)
    return render(request, "catalog/product_list_raw.html",
                  {"form": form, "products": products})
```

Four things your coworkers get **without writing any JavaScript**:

1. **GET, not POST.** Filters belong in the URL: the result is bookmarkable,
   shareable, survives the back button, and is safe to reload. This is *why*
   search forms use `method="get"`.
2. **Sticky UI for free.** Because the form is *bound* to `request.GET`,
   `{{ form.categories }}` re-renders with the user's boxes already ticked and
   the dropdown on their choice. No "remember the selected filter" JS.
3. **Validation & safety for free.** `ModelMultipleChoiceField` rejects
   `?categories=9999`; `ChoiceField` rejects `?sort=;DROP TABLE`. Bad input
   becomes a form error, never a 500 and never an untrusted string handed to
   `.order_by()`.
4. **One place for logic.** `form.filter()` is the single source of truth for
   what the queryset means. Easy to unit-test, no logic in the template.

### Part 2 — django-filter: the same idea, less boilerplate

File: [`catalog/filters.py`](catalog/filters.py).

Once Part 1 clicks, `django-filter` stops looking like magic — it's the exact
same pattern (a form bound to GET) with the `if cd.get(...)` chain replaced by
declarative `Filter`s. `filterset.form` *is* a real Django form, and
`filterset.qs` is the filtered queryset.

```python
class ProductFilter(df.FilterSet):
    q = df.CharFilter(field_name="name", lookup_expr="icontains")
    categories = df.ModelMultipleChoiceFilter(
        field_name="category", queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple,
    )
    in_stock = df.BooleanFilter(widget=forms.CheckboxInput, method="filter_in_stock")
    sort = df.OrderingFilter(fields=(("name","name"),("price","price"),("rating","rating")))
```

The view shrinks to essentially two lines:

```python
f = ProductFilter(request.GET, queryset=Product.objects.select_related("category"))
return render(request, "catalog/product_list.html", {"filter": f})
```

### Part 3 — HTMX, added last, changing zero filtering logic

Files: [`templates/catalog/product_list.html`](catalog/templates/catalog/product_list.html)
and the `product_list` view.

The Python filtering logic from Part 2 does **not** change. We add exactly two things:

**1. A few attributes on the existing `<form>`** — no custom script:

```html
<form method="get"
      hx-get="{% url 'catalog:products' %}"
      hx-target="#product-grid"
      hx-push-url="true"
      hx-trigger="change, keyup changed delay:300ms, submit">
```

`change` fires for checkboxes/dropdown, `keyup … delay:300ms` gives debounced
live search, and `hx-push-url` keeps the URL in sync so results stay shareable.

**2. Return only the grid on HTMX requests**, using
[Django 6.0 template partials](https://docs.djangoproject.com/en/6.0/ref/templates/builtins/#partialdef).
The grid is wrapped in a `{% partialdef grid inline %} … {% endpartialdef %}`
block, and the view renders just that fragment when the request came from HTMX:

```python
template = "catalog/product_list.html"
if request.htmx:                 # set by django-htmx middleware
    template += "#grid"          # render ONLY the {% partialdef grid %} block
return render(request, template, {"filter": f})
```

Measured in this repo: the HTMX partial response is **~2.6 KB** vs **~19.4 KB**
for the full page — same data, ~7× less markup over the wire, and no duplicate
template (the grid is defined once, used both inline and as the partial).

## The payoff: prove it's progressive enhancement

Open the network tab, filter around — you'll see small partial responses swap
into `#product-grid`. Now **disable JavaScript** and do the same filtering: it
falls back to full-page GET reloads and works identically, because all the
logic lives on the server. You never wrote a filtering function in JavaScript.

## Talking points for the session

- **"Front-end filtering" fights the framework.** Client-side filter JS has to
  re-implement validation, state, sorting, and (eventually) pagination — all of
  which Django already does. It also breaks bookmarking/sharing and only works
  once every product is already in the DOM.
- **The URL is the state.** `?q=…&categories=…&sort=…` *is* your app state.
  Forms read it, HTMX pushes it. No client store to keep in sync.
- **HTMX is a transport, not a feature.** It swaps HTML the server already
  knows how to render. If the page works without it, HTMX just makes it faster
  and smoother.

## Exercises

1. Add a **price range** (`min_price` / `max_price`) filter — one `RangeFilter`
   or two `NumberFilter`s. Notice you touch the filter, not the template logic.
2. Add an **"active filters" pills bar** that shows current selections with an
   ✕ to remove each (hint: read `filter.form.cleaned_data`).
3. Add **pagination** (deliberately left out here) and make the page links
   preserve the query string. This is exactly where hand-rolled GET parsing
   falls apart and the form/`django-filter` approach keeps working.
4. Write a unit test for `ProductFilterForm.filter()` / `ProductFilter` — note
   how testable filtering-as-a-form is compared to filtering-in-JavaScript.
```

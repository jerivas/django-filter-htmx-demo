# Filterable product catalog: from JS to Django forms to HTMX

One searchable / filterable / sortable grid of products, built **five ways**.
Each stage is its own Django app so you can read the `views.py` right next to
its template, and diff one stage against the next — the diff *is* the lesson.

> **The thesis:** a filter is just a **`Form` bound to `request.GET`**. Django
> validates it, cleans it, builds the queryset, and re-renders the controls with
> the user's selections already filled in — for free. `django-filter` packages
> that pattern; HTMX only changes how the results are delivered. **You never
> write a line of filtering logic in JavaScript.**

If a coworker reaches for a custom JS function that loops over products and
hides DOM nodes, Stage 0 shows why that's a dead end and Stages 1–4 show the
batteries-included path.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # 54 fake products across 6 categories
python manage.py runserver
```

Open <http://127.0.0.1:8000/> for the landing page, then walk the stages:

| URL | Stage | What it introduces |
|-----|-------|--------------------|
| `/stage0/` | Client-side JS | the anti-pattern — filtering in the browser |
| `/stage1/` | Raw `request.GET` | server-side filtering, by hand |
| `/stage2/` | A Django `Form` | rendering, stickiness & validation for free |
| `/stage3/` | `django-filter` | controls + lookups in one class |
| `/stage4/` | `+ HTMX` | no-reload UX + Django 6.0 template partials |

**Do this once:** filter around in `/stage4/`, then **turn JavaScript off** and
do it again. It still works (full-page GET reloads). That's the payoff of
building on forms + GET first — HTMX is pure enhancement.

## Repo map

```
catalog/            shared: Product/Category models, seed command, base.html, landing page
stage0_clientside/  views.py + templates/  (all products + inline JS)
stage1_raw/         views.py + templates/  (request.GET by hand)
stage2_forms/       views.py + forms.py + templates/
stage3_filters/     views.py + filters.py + templates/
stage4_htmx/        views.py + filters.py + templates/  (HTMX attrs + {% partialdef %})
```

Each stage app is self-contained on purpose — `stage3` and `stage4` even have
their own copy of the `FilterSet` — so you can read one folder top to bottom
without chasing imports, and compare folders side by side.

## The progression (and the pain that motivates each step)

### Stage 0 — Client-side filtering · the anti-pattern
All 54 products are rendered up front; ~40 lines of JavaScript hide and reorder
`<div>`s. It demos fine, and that's the trap.

**Why it's a dead end:**
- The **URL never changes** — you can't bookmark, share, or deep-link a filtered view.
- The **back button does nothing** useful.
- It **only works because every product is already in the DOM**. Add 10,000 products or pagination and it collapses.
- You're **re-implementing** search, sorting, and (eventually) validation in the browser — badly.

→ *The fix: put the filter state in the URL and let the server do the work.*

### Stage 1 — Raw `request.GET` · server-side, by hand
A plain `method="get"` form. The view reads `request.GET` and builds the
queryset. Now the URL holds the state (`?q=…&categories=…&sort=…`) — shareable,
bookmarkable, back-button-friendly.

**But look at everything you do manually** ([`stage1_raw/views.py`](stage1_raw/views.py) + template):
- Coerce category ids to ints yourself (`?categories=abc` **500s** — try it!).
- Maintain an allow-list so `?sort=` can't be dropped straight into `.order_by()`.
- Pass every raw value back to the template *and* re-`checked`/`selected` each control by hand so it stays sticky. Miss one and the form forgets the user's choice.

→ *The fix: a Form already knows how to render, remember, and validate its fields.*

### Stage 2 — A Django `Form` · rendering, stickiness & validation for free
[`stage2_forms/forms.py`](stage2_forms/forms.py) declares the fields once; the
view binds it to `request.GET`:

```python
form = ProductFilterForm(request.GET or None)
if form.is_valid():
    products = form.filter(products)
```

Everything Stage 1 did by hand disappears:
- The template just loops the form (`{% for field in form %}`) — no hand-written `<input>`/`<option>`.
- Because the form is **bound**, every widget re-renders with the user's value already filled in.
- `ModelMultipleChoiceField`/`ChoiceField` reject bogus ids and sort values — `?categories=abc` is now a **form error, not a 500**.

**Remaining smell:** the field declarations and the `if cd.get(...)` filtering
logic live in two places and can drift apart.

→ *The fix: declare the control and its queryset lookup together.*

### Stage 3 — `django-filter` · controls + lookups in one class
[`stage3_filters/filters.py`](stage3_filters/filters.py): each `Filter` is one
field **and** one lookup. The view is two lines:

```python
f = ProductFilter(request.GET, queryset=Product.objects.select_related("category"))
return render(request, "stage3_filters/index.html", {"filter": f})
```

The **template is identical to Stage 2** — because `filter.form` is just a bound
Django form and `filter.qs` is the filtered queryset. The change is all in the
Python. This is the payoff of Stage 2: once you see a `FilterSet` *is* a form,
the library reads as a shortcut, not magic.

→ *Everything above works without a line of JavaScript. Now make it feel instant.*

### Stage 4 — `+ HTMX` · no-reload UX, still just GET
[`stage4_htmx/`](stage4_htmx/) keeps the Stage 3 filtering **byte-for-byte** and
adds exactly two things:

1. **A few `hx-*` attributes** on the existing form — no custom script:
   ```html
   <form method="get"
         hx-get="{% url 'stage4_htmx:index' %}"
         hx-target="#product-grid"
         hx-push-url="true"
         hx-trigger="change, keyup changed delay:300ms, submit">
   ```
   `change` handles checkboxes/dropdown, `keyup … delay:300ms` gives debounced
   live search, and `hx-push-url` keeps the address bar in sync — **the URL is
   shareable again**, closing the loop on Stage 0's complaint.

2. **Return only the grid on HTMX requests** via a
   [Django 6.0 template partial](https://docs.djangoproject.com/en/6.0/ref/templates/language/#template-partials).
   The grid lives in a `{% partialdef grid inline %}…{% endpartialdef %}` block,
   and the view renders just that fragment when `request.htmx` is set:
   ```python
   template = "stage4_htmx/index.html"
   if request.htmx:            # from django-htmx middleware
       template += "#grid"     # render ONLY the {% partialdef grid %} block
   ```
   Measured here: the HTMX response is **~2.6 KB** vs **~7.7 KB** for the full
   page — same data, defined once, no duplicate template.

## Cross-cutting ideas to point out as you go

- **The URL is the state.** Every stage from 1 on reads the same `?q=&categories=&sort=` URL. Forms read it; HTMX pushes it. There's no separate client-side store to keep in sync.
- **GET, not POST.** Filtering is a safe, idempotent read, so it belongs in the query string — which is exactly what makes it bookmarkable and shareable.
- **`select_related("category")`** on the base queryset keeps the grid from doing one extra query per card (N+1).
- **Progressive enhancement.** Stages 1–4 all work with JavaScript disabled; HTMX just removes the full-page reload.

## Exercises

1. Add a **price range** (`min_price`/`max_price`). In Stage 1 you hand-parse two more params; by Stage 3 it's a one-line `RangeFilter`.
2. Add **pagination** and make the page links preserve the query string. This is the classic "aha": painful in Stage 1, nearly free by Stage 3 — and impossible to do sanely in Stage 0.
3. Add an **"active filters" pills bar** with an ✕ to clear each (read `form.cleaned_data` / `filter.form.cleaned_data`).
4. Write a unit test for `ProductFilterForm.filter()` / `ProductFilter` and notice how testable filtering-as-a-form is compared to filtering-in-JavaScript.
```

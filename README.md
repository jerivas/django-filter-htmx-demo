# Filterable product catalog: from JS to Django forms to HTMX

One searchable / filterable / sortable grid of products, built **five ways** —
each a small step up in leverage. Everything lives in a single `demo` app, and
each stage's view (`demo/views/stageN.py`) is self-contained: the form or
FilterSet it uses is defined right there in the file, so you can read one stage
top to bottom and diff it against the next. **The diff is the lesson.**

> **The thesis:** a filter is just a **`Form` bound to `request.GET`**. Django
> validates it, cleans it, builds the queryset, and re-renders the controls with
> the user's selections already filled in — for free. `django-filter` packages
> that pattern; HTMX only changes how the results are delivered. **You never
> write a line of filtering logic in JavaScript.**

## Run it

With [uv](https://docs.astral.sh/uv/) — one command, no setup. Dependencies are
declared inline (PEP 723) in `run.py`, so uv builds a throwaway environment,
then the launcher migrates, seeds 54 demo products the first time, and serves:

```bash
uv run run.py
```

`uv run manage.py <command>` works the same way for anything else (e.g.
`uv run manage.py createsuperuser`) without activating a virtualenv.

<details><summary>Or the classic way, with a virtualenv</summary>

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # 54 fake products across 6 categories
python manage.py runserver
```
</details>

Open <http://127.0.0.1:8000/> for the landing page, then walk the stages:

| URL | Stage | What it introduces |
|-----|-------|--------------------|
| `/stage0/` | Client-side JS | filtering in the browser |
| `/stage1/` | Raw `request.GET` | server-side filtering, by hand |
| `/stage2/` | A Django `Form` | rendering, stickiness & validation for free |
| `/stage3/` | `django-filter` | controls + lookups in one class |
| `/stage4/` | `+ HTMX` | no-reload UX + Django 6.0 template partials |

**Do this once:** filter around in `/stage4/`, then **turn JavaScript off** and
do it again. It still works (full-page GET reloads). That's the payoff of
building on forms + GET first — HTMX is pure enhancement.

## Repo map

```
demo/
  models.py                Product, Category
  urls.py                  one urlconf importing each stage's view
  views/
    home.py                landing page
    stage0.py … stage4.py  one self-contained view per stage (form/FilterSet defined inline)
  templates/demo/
    base.html              shared layout + CSS
    _grid.html             the product grid, shared by stages 1–4
    home.html
    stage0.html … stage4.html
  management/commands/seed.py
config/                    project settings/urls
run.py                     PEP 723 one-command launcher (uv run run.py)
manage.py                  standard Django CLI (also PEP 723 -> uv run manage.py …)
```

The product-grid markup is identical across stages, so it lives once in
`_grid.html`; what actually changes stage to stage is the **form** and the
**view**, which is where your attention should go.

## The progression (and the pain that motivates each step)

### Stage 0 — Client-side filtering
All 54 products are rendered up front and a little JavaScript hides and reorders
them. This is a reasonable first instinct and works fine for a small, static
list. It just has trade-offs worth knowing:

- The **URL doesn't change**, so a filtered view can't be shared or bookmarked, and the back button doesn't track filter changes.
- It relies on **every row already being in the page**; it won't scale to a large catalog or combine with pagination.
- Sorting/matching is re-done in JavaScript — logic the database already provides.

→ *The later stages move filtering to the server to sidestep those trade-offs.*

### Stage 1 — Raw `request.GET` · server-side, by hand
A plain `method="get"` form; the view reads `request.GET` and builds the
queryset ([`demo/views/stage1.py`](demo/views/stage1.py)). The URL now holds the
state (`?q=…&categories=…&sort=…`) — shareable, bookmarkable, back-button-friendly.

**But look at everything you do manually:**
- Coerce category ids to ints yourself (`?categories=abc` raises a 500 — try it).
- Keep an allow-list so `?sort=` can't go straight into `.order_by()`.
- Pass every value back to the template *and* re-`checked`/`selected` each control by hand so it stays sticky. Miss one and the form forgets the user's choice.

→ *A Form already knows how to render, remember, and validate its fields.*

### Stage 2 — A Django `Form` · rendering, stickiness & validation for free
[`demo/views/stage2.py`](demo/views/stage2.py) defines a `ProductFilterForm` and
binds it to `request.GET`:

```python
form = ProductFilterForm(request.GET or None)
if form.is_valid():
    products = form.filter(products)
```

Everything Stage 1 did by hand disappears: the template just loops the form,
each **bound** widget re-renders with the user's value pre-filled, and
`ModelMultipleChoiceField`/`ChoiceField` turn bogus input into a **form error,
not a 500**.

**Remaining smell:** the field declarations and the `if cd.get(...)` filtering
logic live in two places and can drift apart.

### Stage 3 — `django-filter` · controls + lookups in one class
[`demo/views/stage3.py`](demo/views/stage3.py) defines a `ProductFilter` where
each `Filter` is one field **and** one lookup. The view is two lines, and the
**template is identical to Stage 2** — because `filter.form` is just a bound form
and `filter.qs` is the filtered queryset. Once you see that a `FilterSet` *is* a
form, the library reads as a shortcut, not magic.

→ *Everything above works without any JavaScript. Now make it feel instant.*

### Stage 4 — `+ HTMX` · no-reload UX, still just GET
[`demo/views/stage4.py`](demo/views/stage4.py) keeps the Stage 3 filtering
**byte-for-byte** and adds two things:

1. **A few `hx-*` attributes** on the existing form — no custom script:
   ```html
   <form method="get"
         hx-get="{% url 'demo:stage4' %}"
         hx-target="#product-grid"
         hx-push-url="true"
         hx-trigger="change, keyup changed delay:300ms, submit">
   ```
   `change` handles the checkboxes/dropdown, `keyup … delay:300ms` gives debounced
   live search, and `hx-push-url` keeps the address bar in sync — **the URL stays
   shareable**.

2. **Return only the grid on HTMX requests** via a
   [Django 6.0 template partial](https://docs.djangoproject.com/en/6.0/ref/templates/language/#template-partials):
   ```python
   template = "demo/stage4.html"
   if request.htmx:            # from django-htmx middleware
       template += "#grid"     # render ONLY the {% partialdef grid %} block
   ```
   Measured here: the HTMX response is **~2.1 KB** vs **~7.2 KB** for the full
   page — same data, defined once (the partial just `{% include %}`s `_grid.html`).

## Cross-cutting ideas to point out as you go

- **The URL is the state.** Every stage from 1 on reads the same `?q=&categories=&sort=` URL. Forms read it; HTMX pushes it. No separate client-side store.
- **GET, not POST.** Filtering is a safe, idempotent read, so it belongs in the query string — which is what makes it bookmarkable and shareable.
- **`select_related("category")`** on the base queryset keeps the grid from doing one query per card (N+1).
- **Progressive enhancement.** Stages 1–4 all work with JavaScript disabled; HTMX just removes the reload.

## Exercises

1. Add a **price range** (`min_price`/`max_price`). In Stage 1 you hand-parse two more params; by Stage 3 it's a one-line `RangeFilter`.
2. Add **pagination** and make the page links preserve the query string — painful in Stage 1, nearly free by Stage 3.
3. Add an **"active filters" pills bar** with an ✕ to clear each (read `form.cleaned_data` / `filter.form.cleaned_data`).
4. Write a unit test for `ProductFilterForm.filter()` / `ProductFilter` and notice how testable filtering-as-a-form is.
```

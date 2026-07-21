# Filterable product catalog: from JS to Django forms to HTMX

One searchable / filterable / sortable grid of products, built **five ways** —
each a small step up in leverage. Read a stage's view next to its template, then
diff it against the next stage. **The diff is the lesson.**

> **The thesis:** a filter is just a **`Form` bound to `request.GET`**. Django
> validates it, cleans it, builds the queryset, and re-renders the controls with
> the user's selections already filled in — for free. `django-filter` packages
> that pattern; HTMX only changes how the results are delivered. **You never
> write a line of filtering logic in JavaScript.**

## Run it

```bash
uv run run.py
```

One command — [uv](https://docs.astral.sh/uv/) installs the dependencies, seeds
54 demo products, and serves at <http://127.0.0.1:8000/>.

> **Where to look:** the lessons are in `demo/views/stageN.py` and
> `demo/templates/demo/stageN.html` (one self-contained pair per stage).
> Everything else — `run.py`, `manage.py`, `config/`, `migrations/` — is just
> plumbing to make the demo boot. Ignore it.

Then walk the stages:

| URL | Stage | What it introduces |
|-----|-------|--------------------|
| `/stage0/` | Client-side JS | filtering in the browser |
| `/stage1/` | Raw `request.GET` | server-side filtering, by hand |
| `/stage2/` | A Django `Form` | rendering, stickiness & validation for free |
| `/stage3/` | `django-filter` | controls + lookups in one class |
| `/stage4/` | `+ HTMX` | no-reload UX + Django 6.0 template partials |

**Do this once:** filter around in `/stage4/`, then **turn JavaScript off** and
do it again. It still works (full-page GET reloads) — HTMX is pure enhancement.

## The progression (and the pain that motivates each step)

### Stage 0 — Client-side filtering
All 54 products are rendered up front and a little JavaScript hides and reorders
them. A reasonable first instinct that works fine for a small, static list — but
with trade-offs:

- The **URL doesn't change**, so a filtered view can't be shared or bookmarked, and the back button doesn't track it.
- It relies on **every row already being in the page**; it won't scale or combine with pagination.
- Matching/sorting is re-done in JavaScript — logic the database already provides.

→ *The later stages move filtering to the server to sidestep all three.*

### Stage 1 — Raw `request.GET`, by hand
A plain `method="get"` form; the view reads `request.GET` and builds the
queryset. The URL now holds the state (`?q=…&categories=…&sort=…`) — shareable,
bookmarkable, back-button-friendly. **But look at everything you do manually:**

- Coerce category ids to ints yourself (`?categories=abc` raises a 500 — try it).
- Keep an allow-list so `?sort=` can't go straight into `.order_by()`.
- Re-`checked`/`selected` each control by hand so it stays sticky. Miss one and the form forgets the user's choice.

→ *A Form already knows how to render, remember, and validate its fields.*

### Stage 2 — A Django `Form`
`ProductFilterForm` bound to `request.GET`:

```python
form = ProductFilterForm(request.GET or None)
if form.is_valid():
    products = form.filter(products)
```

Everything Stage 1 did by hand disappears: the template just loops the form,
each **bound** widget re-renders with the user's value pre-filled, and the fields
turn bogus input into a **form error, not a 500**.

**Remaining smell:** the field declarations and the `if cd.get(...)` filtering
logic live in two places and can drift apart.

### Stage 3 — `django-filter`
`ProductFilter` declares each control **and** its lookup on one line. The view is
two lines, and the **template is identical to Stage 2** — because `filter.form`
is just a bound form and `filter.qs` the filtered queryset. Once you see that a
`FilterSet` *is* a form, the library reads as a shortcut, not magic.

→ *Everything above works without any JavaScript. Now make it feel instant.*

### Stage 4 — `+ HTMX`
Keeps the Stage 3 filtering **byte-for-byte** and adds two things:

1. **A few `hx-*` attributes** on the existing form (no custom script):
   ```html
   <form method="get"
         hx-get="{% url 'demo:stage4' %}"
         hx-target="#product-grid"
         hx-push-url="true"
         hx-trigger="change, keyup changed delay:300ms, submit">
   ```
   `change` handles the checkboxes/dropdown, `keyup … delay:300ms` gives debounced
   live search, and `hx-push-url` keeps the URL shareable.

2. **Return only the grid on HTMX requests**, via a Django 6.0 template partial:
   ```python
   template = "demo/stage4.html"
   if request.htmx:            # from django-htmx middleware
       template += "#grid"     # render ONLY the {% partialdef grid %} block
   ```
   Here that's a **~2 KB** response instead of the **~7 KB** full page — same
   data, same code, just less markup over the wire.

## Ideas worth pointing out along the way

- **The URL is the state.** Every stage from 1 on reads the same `?q=&categories=&sort=` URL. Forms read it; HTMX pushes it. No client-side store to keep in sync.
- **GET, not POST.** Filtering is a safe, idempotent read — that's *why* it goes in the query string, and why it's bookmarkable.
- **Progressive enhancement.** Stages 1–4 all work with JavaScript off; HTMX only removes the reload.

## Exercises

1. Add a **price range** (`min_price`/`max_price`) — hand-parsed in Stage 1, a one-line `RangeFilter` by Stage 3.
2. Add **pagination** that preserves the query string — painful in Stage 1, nearly free by Stage 3.
3. Add an **"active filters" pills bar** with an ✕ to clear each (read `cleaned_data`).
4. Unit-test `ProductFilterForm.filter()` / `ProductFilter` and notice how testable filtering-as-a-form is.

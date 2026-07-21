from django.shortcuts import render

STAGES = [
    ("stage0_clientside:index", "Stage 0 — Client-side JS (the anti-pattern)",
     "All products shipped to the browser; JavaScript hides/sorts them. Notice the URL never changes."),
    ("stage1_raw:index", "Stage 1 — Raw request.GET, no form",
     "Filtering logic reads request.GET by hand. Markup and sticky state written manually."),
    ("stage2_forms:index", "Stage 2 — A Django Form class",
     "A forms.Form renders the controls, keeps them sticky, and validates input for us."),
    ("stage3_filters:index", "Stage 3 — django-filter",
     "One FilterSet declares the controls AND the queryset lookups together."),
    ("stage4_htmx:index", "Stage 4 — + HTMX & Django 6 partials",
     "Same server logic; HTMX swaps just the grid for an SPA feel. Works with JS off, too."),
]


def home(request):
    return render(request, "catalog/home.html", {"stages": STAGES})

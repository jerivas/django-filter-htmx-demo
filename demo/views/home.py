from django.shortcuts import render

STAGES = [
    ("demo:stage0", "Stage 0 — Client-side filtering",
     "Filter in the browser with a little JavaScript. Fine for small, static lists."),
    ("demo:stage1", "Stage 1 — Raw request.GET",
     "Move filtering to the server, reading request.GET by hand."),
    ("demo:stage2", "Stage 2 — A Django Form",
     "A forms.Form renders the controls, keeps them sticky, and validates input."),
    ("demo:stage3", "Stage 3 — django-filter",
     "One FilterSet declares the controls and the queryset lookups together."),
    ("demo:stage4", "Stage 4 — + HTMX & Django 6 partials",
     "Same server logic; HTMX swaps just the grid. Still works with JS off."),
]


def index(request):
    return render(request, "demo/home.html", {"stages": STAGES})

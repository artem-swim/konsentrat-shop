import json

from django.db.models import Min, Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Bundle, Category, Product, Variant

MAX_COMPARE = 4


def _products():
    return (Product.objects.filter(is_active=True)
            .select_related("category")
            .prefetch_related(Prefetch("variants", queryset=Variant.objects.exclude(availability=Variant.OUT)))
            .annotate(min_price=Min("variants__price")))


def home(request):
    return render(request, "shop/home.html", {
        "categories": Category.objects.all(),
        "bundles": Bundle.objects.filter(is_active=True)[:3],
        "products": _products().filter(category__slug="masla")[:8],
    })


def catalog(request):
    return render(request, "shop/catalog.html", {"categories": Category.objects.all()})


def category(request, slug):
    cat = get_object_or_404(Category, slug=slug)
    sort = request.GET.get("sort", "")
    use = request.GET.get("use", "")
    products = _products().filter(category=cat)
    if use == "fry":
        products = products.filter(suitable_for_frying=True)
    elif use == "salad":
        products = products.filter(taste_score__gte=4)
    if sort == "price":
        products = products.order_by("min_price")
    elif sort == "-price":
        products = products.order_by("-min_price")
    return render(request, "shop/category.html", {
        "category": cat, "products": products, "sort": sort, "use": use, "categories": Category.objects.all()})


def product(request, category_slug, slug):
    p = get_object_or_404(_products(), slug=slug, category__slug=category_slug)
    variants = list(p.variants.all())
    related = _products().filter(category=p.category).exclude(pk=p.pk)[:4]
    offers = [{"@type": "Offer", "price": v.price, "priceCurrency": "RUB",
               "name": v.label, "sku": v.sku or f"{p.slug}-{v.multiplier}x{v.size}",
               "availability": "https://schema.org/" + ("OutOfStock" if v.availability == Variant.OUT else "InStock"),
               "url": request.build_absolute_uri()} for v in variants]
    jsonld = json.dumps({"@context": "https://schema.org", "@type": "Product",
                         "name": f"{p.name} {p.subtitle}".strip(), "description": p.description or p.name,
                         "brand": {"@type": "Brand", "name": "Концентрат природы"}, "offers": offers},
                        ensure_ascii=False).replace("<", "\\u003c")
    return render(request, "shop/product.html", {
        "jsonld": jsonld, "product": p, "variants": variants, "related": related,
        "in_compare": p.pk in request.session.get("compare", []),
        "bundles": Bundle.objects.filter(is_active=True, composition__icontains=p.name.lower().split()[0])[:3],
    })


def bundles(request):
    return render(request, "shop/bundles.html", {"bundles": Bundle.objects.filter(is_active=True)})


def bundle(request, slug):
    return render(request, "shop/bundle.html", {"bundle": get_object_or_404(Bundle, slug=slug, is_active=True)})


def search(request):
    q = request.GET.get("q", "").strip()
    results = []
    if len(q) >= 2:
        results = _products().filter(Q(name__icontains=q) | Q(subtitle__icontains=q) | Q(description__icontains=q))
        # SQLite не умеет icontains для кириллицы без учёта регистра; ищем и по Title-варианту
        if not results:
            results = _products().filter(Q(name__icontains=q.capitalize()) | Q(name__icontains=q.lower()))
    return render(request, "shop/search.html", {"q": q, "results": results})


@require_POST
def compare_toggle(request, pk):
    p = get_object_or_404(Product, pk=pk, is_active=True)
    ids = request.session.get("compare", [])
    if p.pk in ids:
        ids.remove(p.pk)
    elif len(ids) < MAX_COMPARE:
        ids.append(p.pk)
    request.session["compare"] = ids
    return redirect(request.POST.get("next") or "compare")


def compare(request):
    ids = request.session.get("compare", [])
    items = list(_products().filter(pk__in=ids))
    items.sort(key=lambda p: ids.index(p.pk))
    rows = []
    for p in items:
        v100 = next((v for v in p.variants.all() if v.multiplier == 1 and v.size in (100, 150)), None) \
            or next(iter(p.variants.all()), None)
        rows.append((p, v100))
    return render(request, "shop/compare.html", {"rows": rows, "max": MAX_COMPARE})

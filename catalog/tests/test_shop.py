import json

import pytest
from django.contrib.auth.models import User
from django.core.management import call_command

from catalog.models import Variant


@pytest.fixture
def loaded(db):
    call_command("load_catalog")


def test_pages_ok(client, loaded):
    for url in ["/", "/catalog/", "/catalog/masla/", "/catalog/kashi/", "/catalog/nabory/",
                "/catalog/nabory/znakomstvo/", "/catalog/masla/lnyanoe/", "/compare/",
                "/sitemap.xml", "/robots.txt", "/search/?q=льня"]:
        r = client.get(url)
        assert r.status_code == 200, url


def test_product_jsonld_and_prices(client, loaded):
    r = client.get("/catalog/masla/gkhi/")
    html = r.content.decode()
    assert "application/ld+json" in html and "2 × 500 мл" in html
    data = json.loads(html.split('application/ld+json">')[1].split("</script>")[0])
    assert data["@type"] == "Product" and len(data["offers"]) == 3


def test_search(client, loaded):
    assert "Льняное" in client.get("/search/?q=льняное").content.decode()
    assert "Ничего не найдено" in client.get("/search/?q=zzzz").content.decode()


def test_wrong_category_404(client, loaded):
    assert client.get("/catalog/kashi/lnyanoe/").status_code == 404


def test_compare_limit(client, loaded):
    from catalog.models import Product
    for p in Product.objects.all()[:6]:
        client.post(f"/compare/toggle/{p.pk}/")
    assert client.session["compare"].__len__() == 4
    assert client.get("/compare/").status_code == 200


def test_sitemap_has_products(client, loaded):
    body = client.get("/sitemap.xml").content.decode()
    assert "/catalog/masla/amarantovoe/" in body


def test_mass_price_change(client, loaded):
    User.objects.create_superuser("a", "a@a.ru", "p")
    client.login(username="a", password="p")
    ids = list(Variant.objects.filter(product__slug="lnyanoe").values_list("pk", flat=True))
    before = {v.pk: v.price for v in Variant.objects.filter(pk__in=ids)}
    data = {"action": "change_prices", "_selected_action": ids, "apply": "1",
            "mode": "percent", "value": "-10", "round_to": "10", "keep_old": "on"}
    r = client.post("/admin/catalog/variant/", data)
    assert r.status_code == 302
    for v in Variant.objects.filter(pk__in=ids):
        assert v.price < before[v.pk] and v.old_price == before[v.pk] and v.price % 10 == 0

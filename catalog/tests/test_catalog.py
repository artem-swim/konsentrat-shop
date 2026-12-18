import pytest
from django.core.management import call_command

from catalog.models import Bundle, Product, Variant


@pytest.fixture
def loaded(db):
    call_command("load_catalog")


def test_counts(loaded):
    assert Product.objects.count() == 22 + 2 + 5 + 5 + 5
    assert Bundle.objects.count() == 10


def test_idempotent(loaded):
    n = Variant.objects.count()
    call_command("load_catalog")
    assert Variant.objects.count() == n


def test_prices(loaded):
    v = Variant.objects.get(product__slug="amarantovoe", size=100, multiplier=1)
    assert v.price == 7800 and v.label == "100 мл"
    v = Variant.objects.get(product__slug="gkhi", size=500, multiplier=2)
    assert v.label == "2 × 500 мл" and v.price == 3100
    assert not Variant.objects.filter(product__slug="gkhi", size=100).exists()


def test_price_per_100(loaded):
    v = Variant.objects.get(product__slug="lnyanoe", size=500, multiplier=1)
    assert v.price_per_100 == 220.0


def test_bundle_discount(loaded):
    assert Bundle.objects.get(slug="znakomstvo").discount_percent == 20


def test_roles(loaded):
    call_command("setup_roles")
    from django.contrib.auth.models import Group
    assert Group.objects.filter(name__in=["Менеджер", "Контент-менеджер"]).count() == 2

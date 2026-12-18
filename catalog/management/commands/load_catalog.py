from django.core.management.base import BaseCommand
from django.db import transaction

from catalog import seed_data as d
from catalog.models import Bundle, Category, Product, Variant
from catalog.utils import slugify_ru


class Command(BaseCommand):
    help = "Загружает каталог из прайса (идемпотентно: повторный запуск обновляет цены)."

    @transaction.atomic
    def handle(self, *args, **opts):
        cats = {}
        for i, (name, _unit) in enumerate([
            ("Масла", "ml"), ("Суперфуды", "ml"), ("Каши", "g"),
            ("Клетчатка", "g"), ("Свежие семена", "g"),
        ]):
            cats[name], _ = Category.objects.get_or_create(
                slug=slugify_ru(name), defaults={"name": name, "order": i})

        def upsert(cat, name, sub, unit, sizes, prices, taste=None, fry=False, order=0):
            origin = sub if sub in ("эфиопский", "индийский", "штирийское", "болгарское") else ""
            slug = slugify_ru(f"{name} {origin}")
            if cat not in ("Масла", "Суперфуды"):
                slug = f"{cats[cat].slug}-{slug}"
            p, _ = Product.objects.update_or_create(slug=slug, defaults={
                "category": cats[cat], "name": name, "subtitle": sub, "unit": unit,
                "taste_score": taste, "suitable_for_frying": fry, "order": order})
            for (size, mult), price in zip(sizes, prices):
                if price is None:
                    continue
                Variant.objects.update_or_create(
                    product=p, size=size, multiplier=mult, defaults={"price": price})

        for i, (n, s, pr, t, f) in enumerate(d.OILS):
            upsert("Масла", n, s, "ml", d.OIL_SIZES, pr, t, f, i)
        for i, (n, s, pr, t, f) in enumerate(d.SUPERFOODS):
            upsert("Суперфуды", n, s, "ml", d.OIL_SIZES, pr, t, f, i)
        for cat, rows in [("Каши", d.PORRIDGES), ("Клетчатка", d.FIBERS), ("Свежие семена", d.SEEDS)]:
            for i, (n, s, pr) in enumerate(rows):
                upsert(cat, n, s, "g", d.GRAM_SIZES, pr, order=i)
        for i, (n, comp, price, old) in enumerate(d.BUNDLES):
            Bundle.objects.update_or_create(slug=slugify_ru(n), defaults={
                "name": n, "composition": comp, "price": price, "old_price": old, "order": i})
        self.stdout.write(self.style.SUCCESS(
            f"Товаров: {Product.objects.count()}, вариаций: {Variant.objects.count()}, наборов: {Bundle.objects.count()}"))

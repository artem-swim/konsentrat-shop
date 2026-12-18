from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Bundle, Category, Product


class StaticSitemap(Sitemap):
    priority = 0.8

    def items(self):
        return ["home", "catalog", "bundles"]

    def location(self, item):
        return reverse(item)


class CategorySitemap(Sitemap):
    priority = 0.9

    def items(self):
        return Category.objects.all()

    def location(self, obj):
        return reverse("category", args=[obj.slug])


class ProductSitemap(Sitemap):
    priority = 0.7

    def items(self):
        return Product.objects.filter(is_active=True).select_related("category")

    def location(self, obj):
        return reverse("product", args=[obj.category.slug, obj.slug])


class BundleSitemap(Sitemap):
    priority = 0.6

    def items(self):
        return Bundle.objects.filter(is_active=True)

    def location(self, obj):
        return reverse("bundle", args=[obj.slug])


SITEMAPS = {"static": StaticSitemap, "categories": CategorySitemap, "products": ProductSitemap, "bundles": BundleSitemap}

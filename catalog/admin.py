from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin

from .models import Bundle, Category, Product, Variant


class VariantResource(resources.ModelResource):
    class Meta:
        model = Variant
        fields = ("id", "product", "size", "multiplier", "price", "old_price", "availability", "sku")
        export_order = fields


class ProductResource(resources.ModelResource):
    class Meta:
        model = Product
        fields = ("id", "category", "name", "subtitle", "slug", "unit", "is_active", "origin")


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_classes = [ProductResource]
    list_display = ("name", "subtitle", "category", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "subtitle")
    inlines = [VariantInline]


@admin.register(Variant)
class VariantAdmin(ImportExportModelAdmin):
    resource_classes = [VariantResource]
    list_display = ("product", "size", "multiplier", "price", "old_price", "availability")
    list_filter = ("availability", "product__category")
    list_editable = ("price", "old_price", "availability")
    search_fields = ("product__name",)


@admin.register(Bundle)
class BundleAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "old_price", "is_active")
    prepopulated_fields = {"slug": ("name",)}

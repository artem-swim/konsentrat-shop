from django import forms
from django.contrib import admin, messages
from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.shortcuts import redirect, render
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


class PriceChangeForm(forms.Form):
    _selected_action = forms.CharField(widget=forms.MultipleHiddenInput)
    mode = forms.ChoiceField(label="Как менять", choices=[("percent", "На процент"), ("amount", "На сумму, ₽")])
    value = forms.DecimalField(label="Значение (минус — снизить)", decimal_places=2)
    round_to = forms.ChoiceField(label="Округлять до", choices=[("1", "1 ₽"), ("10", "10 ₽")], initial="10")
    keep_old = forms.BooleanField(label="Записать прежнюю цену как «старую» (акция)", required=False)


def change_prices(modeladmin, request, queryset):
    """Массовое изменение цен выбранных вариаций (для товаров — всех их вариаций)."""
    if queryset.model is Product:
        queryset = Variant.objects.filter(product__in=queryset)
    if "apply" in request.POST:
        form = PriceChangeForm(request.POST)
        if form.is_valid():
            mode, value = form.cleaned_data["mode"], form.cleaned_data["value"]
            step = int(form.cleaned_data["round_to"])
            n = 0
            for v in Variant.objects.filter(pk__in=queryset.values_list("pk", flat=True)):
                new = v.price * (1 + value / 100) if mode == "percent" else v.price + value
                new = max(step, int(round(float(new) / step)) * step)
                if new == v.price:
                    continue
                if form.cleaned_data["keep_old"] and new < v.price:
                    v.old_price = v.price
                elif not form.cleaned_data["keep_old"]:
                    v.old_price = None
                v.price = new
                v.save()
                n += 1
            messages.success(request, f"Цены изменены у {n} вариаций.")
            return redirect(request.get_full_path())
    else:
        form = PriceChangeForm(initial={"_selected_action": request.POST.getlist(ACTION_CHECKBOX_NAME)})
    return render(request, "admin/change_prices.html", {
        "form": form, "count": queryset.count(), "title": "Массовое изменение цен",
        "action": request.POST.get("action"), "opts": modeladmin.model._meta,
    })


change_prices.short_description = "Изменить цены…"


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
    actions = [change_prices]


@admin.register(Variant)
class VariantAdmin(ImportExportModelAdmin):
    resource_classes = [VariantResource]
    list_display = ("product", "size", "multiplier", "price", "old_price", "availability")
    list_filter = ("availability", "product__category")
    list_editable = ("price", "old_price", "availability")
    search_fields = ("product__name",)
    actions = [change_prices]


@admin.register(Bundle)
class BundleAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "old_price", "is_active")
    prepopulated_fields = {"slug": ("name",)}

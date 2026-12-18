from django.db import models


class Category(models.Model):
    name = models.CharField("Название", max_length=100)
    slug = models.SlugField("Адрес (slug)", unique=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)
    seo_title = models.CharField("SEO title", max_length=200, blank=True)
    seo_description = models.CharField("SEO description", max_length=300, blank=True)
    h1 = models.CharField("H1", max_length=200, blank=True)
    intro = models.TextField("Вводный текст", blank=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


class Product(models.Model):
    UNIT_ML = "ml"
    UNIT_G = "g"
    UNITS = [(UNIT_ML, "мл"), (UNIT_G, "г")]

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", verbose_name="Категория")
    name = models.CharField("Название", max_length=150)
    subtitle = models.CharField("Уточнение (происхождение, вид)", max_length=150, blank=True)
    slug = models.SlugField("Адрес (slug)", unique=True)
    unit = models.CharField("Единица", max_length=2, choices=UNITS, default=UNIT_ML)
    description = models.TextField("Описание", blank=True)
    origin = models.CharField("Происхождение сырья", max_length=200, blank=True)
    taste_score = models.PositiveSmallIntegerField("Вкусовая оценка 1–5", null=True, blank=True)
    suitable_for_frying = models.BooleanField("Подходит для лёгкой обжарки", default=False)
    is_active = models.BooleanField("Показывать на сайте", default=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)
    seo_title = models.CharField("SEO title", max_length=200, blank=True)
    seo_description = models.CharField("SEO description", max_length=300, blank=True)
    h1 = models.CharField("H1", max_length=200, blank=True)

    class Meta:
        ordering = ["category__order", "order", "name"]
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self):
        return f"{self.name} ({self.subtitle})" if self.subtitle else self.name


class Variant(models.Model):
    AVAILABLE = "in_stock"
    ON_ORDER = "on_order"
    OUT = "out"
    AVAILABILITY = [(AVAILABLE, "В наличии"), (ON_ORDER, "Под заказ"), (OUT, "Нет в наличии")]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants", verbose_name="Товар")
    size = models.PositiveIntegerField("Объём / вес (мл или г)")
    multiplier = models.PositiveSmallIntegerField("Количество упаковок", default=1, help_text="2 для варианта «2 × 500»")
    price = models.PositiveIntegerField("Цена, ₽")
    old_price = models.PositiveIntegerField("Старая цена, ₽", null=True, blank=True)
    availability = models.CharField("Наличие", max_length=10, choices=AVAILABILITY, default=ON_ORDER)
    sku = models.CharField("Артикул", max_length=50, blank=True)

    class Meta:
        ordering = ["product", "multiplier", "size"]
        unique_together = [("product", "size", "multiplier")]
        verbose_name = "Вариация"
        verbose_name_plural = "Вариации"

    @property
    def total_size(self):
        return self.size * self.multiplier

    @property
    def label(self):
        unit = self.product.get_unit_display()
        if self.multiplier > 1:
            return f"{self.multiplier} × {self.size} {unit}"
        return f"{self.size} {unit}"

    @property
    def price_per_100(self):
        return round(self.price / self.total_size * 100, 1)

    def __str__(self):
        return f"{self.product.name}, {self.label}"


class Bundle(models.Model):
    name = models.CharField("Название", max_length=100)
    slug = models.SlugField("Адрес (slug)", unique=True)
    composition = models.TextField("Состав набора")
    price = models.PositiveIntegerField("Цена, ₽")
    old_price = models.PositiveIntegerField("Старая цена, ₽", null=True, blank=True)
    is_active = models.BooleanField("Показывать на сайте", default=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)
    seo_title = models.CharField("SEO title", max_length=200, blank=True)
    seo_description = models.CharField("SEO description", max_length=300, blank=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Набор"
        verbose_name_plural = "Наборы"

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return round((1 - self.price / self.old_price) * 100)
        return 0

    def __str__(self):
        return self.name

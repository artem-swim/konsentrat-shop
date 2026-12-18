from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalog/", views.catalog, name="catalog"),
    path("catalog/nabory/", views.bundles, name="bundles"),
    path("catalog/nabory/<slug:slug>/", views.bundle, name="bundle"),
    path("catalog/<slug:slug>/", views.category, name="category"),
    path("catalog/<slug:category_slug>/<slug:slug>/", views.product, name="product"),
    path("search/", views.search, name="search"),
    path("compare/", views.compare, name="compare"),
    path("compare/toggle/<int:pk>/", views.compare_toggle, name="compare_toggle"),
]

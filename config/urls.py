from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path

from catalog.sitemaps import SITEMAPS


def robots(request):
    host = request.build_absolute_uri("/")[:-1]
    body = f"User-agent: *\nDisallow: /admin/\nDisallow: /search/\nDisallow: /compare/\nSitemap: {host}/sitemap.xml\n"
    return HttpResponse(body, content_type="text/plain")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", robots),
    path("", include("catalog.urls")),
]

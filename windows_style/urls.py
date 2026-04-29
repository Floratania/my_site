from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic.base import RedirectView

urlpatterns = [
    path('', include('products.urls')),
    path('admin/', admin.site.urls),

    # Використовуйте settings.STATIC_URL для надійності
    path('robots.txt', RedirectView.as_view(url=settings.STATIC_URL + 'robots.txt')),
    path('googlef3ae438d37ae78f7.html', RedirectView.as_view(url=settings.STATIC_URL + 'googlef3ae438d37ae78f7.html')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
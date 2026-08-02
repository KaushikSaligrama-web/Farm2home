from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import welcome   # ← Import welcome view

urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('', welcome, name='welcome'),                 # ← Welcome page (first page)
    path('products/', include('products.urls')),       # ← products moved here
    path('accounts/', include('accounts.urls')),
    path('orders/', include('orders.urls')),
    path('delivery/', include('delivery.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
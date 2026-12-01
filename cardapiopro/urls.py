from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from notificacoes.views import service_worker

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('painel/', include('lojas.urls')),
    path('painel/', include('cardapio.urls')),
    path('painel/', include('pedidos.urls_painel')),
    path('painel/', include('clientes.urls')),
    path('', include('pedidos.urls_publico')),
    path('painel/notificacoes/', include('notificacoes.urls')),
    path('service-worker.js', service_worker, name='service_worker'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

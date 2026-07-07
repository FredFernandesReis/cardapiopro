from django.urls import re_path

from pedidos.consumers import PedidoConsumer

websocket_urlpatterns = [
    re_path(r'ws/pedidos/(?P<loja_id>\d+)/$', PedidoConsumer.as_asgi()),
]

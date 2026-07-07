from django.urls import path
from . import views

urlpatterns = [
    path('pedidos/', views.pedidos_painel, name='pedidos_painel'),
    path('pedidos/<int:pk>/', views.pedido_detalhe, name='pedido_detalhe'),
    path('pedidos/<int:pk>/status/', views.pedido_atualizar_status, name='pedido_atualizar_status'),
]

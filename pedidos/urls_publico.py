from django.urls import path
from . import views

urlpatterns = [
    path('<slug:slug>/', views.cardapio_publico, name='cardapio_publico'),
    path('<slug:slug>/produto/<int:produto_id>/', views.produto_detalhe_publico, name='produto_detalhe_publico'),
    path('<slug:slug>/carrinho/', views.carrinho_ver, name='carrinho_ver'),
    path('<slug:slug>/carrinho/adicionar/', views.carrinho_adicionar, name='carrinho_adicionar'),
    path('<slug:slug>/carrinho/atualizar/', views.carrinho_atualizar, name='carrinho_atualizar'),
    path('<slug:slug>/carrinho/remover/', views.carrinho_remover, name='carrinho_remover'),
    path('<slug:slug>/checkout/', views.checkout_view, name='checkout'),
]

from django.urls import path
from . import views

urlpatterns = [
    path('categorias/', views.categorias_list, name='categorias_list'),
    path('categorias/nova/', views.categoria_criar, name='categoria_criar'),
    path('categorias/<int:pk>/editar/', views.categoria_editar, name='categoria_editar'),
    path('categorias/<int:pk>/excluir/', views.categoria_excluir, name='categoria_excluir'),
    path('produtos/', views.produtos_list, name='produtos_list'),
    path('produtos/novo/', views.produto_criar, name='produto_criar'),
    path('produtos/<int:pk>/editar/', views.produto_editar, name='produto_editar'),
    path('produtos/<int:pk>/excluir/', views.produto_excluir, name='produto_excluir'),
    path('produtos/<int:produto_id>/adicionais/', views.adicionais_list, name='adicionais_list'),
    path('produtos/<int:produto_id>/adicionais/novo/', views.adicional_criar, name='adicional_criar'),
    path('produtos/<int:produto_id>/adicionais/<int:pk>/editar/', views.adicional_editar, name='adicional_editar'),
    path('produtos/<int:produto_id>/adicionais/<int:pk>/excluir/', views.adicional_excluir, name='adicional_excluir'),
]

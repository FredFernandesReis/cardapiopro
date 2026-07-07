from django.urls import path
from . import views
from lojas import views as lojas_views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('criar-loja/', lojas_views.criar_loja_landing, name='criar_loja'),
    path('criar-loja/etapa/<int:etapa>/', lojas_views.criar_loja_etapa, name='criar_loja_etapa'),
    path('criar-loja/sucesso/', lojas_views.cadastro_sucesso, name='cadastro_sucesso'),
    path('api/verificar-slug/', lojas_views.verificar_slug, name='verificar_slug'),
]

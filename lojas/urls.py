from django.urls import path
from . import views

urlpatterns = [
    path('superadmin/lojas/', views.SuperAdminLojaListView.as_view(), name='superadmin_lojas'),
    path('superadmin/lojas/nova/', views.SuperAdminLojaCreateView.as_view(), name='superadmin_loja_criar'),
    path('superadmin/lojas/<int:pk>/editar/', views.SuperAdminLojaUpdateView.as_view(), name='superadmin_loja_editar'),
    path('superadmin/lojas/<int:loja_id>/usuario/', views.superadmin_criar_usuario, name='superadmin_criar_usuario'),
    path('superadmin/lojas/<int:loja_id>/gerenciar/', views.superadmin_selecionar_loja, name='superadmin_selecionar_loja'),
    path('superadmin/lojas/<int:loja_id>/ativar-pro/', views.superadmin_ativar_pro, name='superadmin_ativar_pro'),
    path('plano/', views.plano_view, name='plano'),
    path('configuracoes/', views.ConfiguracoesView.as_view(), name='configuracoes'),
    path('mensagens-whatsapp/', views.mensagens_whatsapp_view, name='mensagens_whatsapp'),
    path('qrcode/', views.qrcode_view, name='qrcode'),
    path('qrcode/download/', views.qrcode_download, name='qrcode_download'),
    path('toggle-status/', views.toggle_status_loja, name='toggle_status_loja'),
]

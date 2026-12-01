
from django.urls import path
from . import views

app_name = 'notificacoes'

urlpatterns = [
    path('inscrever/', views.inscrever_push, name='inscrever_push'),
    path('cancelar/', views.cancelar_push, name='cancelar_push'),
]

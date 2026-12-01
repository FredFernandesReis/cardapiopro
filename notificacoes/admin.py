
from django.contrib import admin
from .models import InscricaoPush


@admin.register(InscricaoPush)
class InscricaoPushAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'loja',
        'usuario',
        'ativo',
        'criado_em',
        'atualizado_em',
    )

    list_filter = ('ativo', 'criado_em')
    search_fields = ('loja__nome', 'usuario__username', 'endpoint')
    readonly_fields = ('criado_em', 'atualizado_em')

    ordering = ('-criado_em',)

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from lojas.models import Loja, PerfilUsuario, MensagemWhatsApp
from cardapio.models import Categoria, Produto, Adicional
from pedidos.models import Pedido, ItemPedido
from clientes.models import Cliente


class PerfilInline(admin.StackedInline):
    model = PerfilUsuario
    can_delete = False


class CustomUserAdmin(UserAdmin):
    inlines = [PerfilInline]


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(Loja)
class LojaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'slug', 'plano', 'plano_expira_em', 'status', 'ativa', 'telefone']
    list_filter = ['plano', 'ativa', 'status']
    prepopulated_fields = {'slug': ('nome',)}
    search_fields = ['nome', 'slug']


@admin.register(MensagemWhatsApp)
class MensagemWhatsAppAdmin(admin.ModelAdmin):
    list_display = ['loja', 'status', 'ativa']


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'loja', 'ordem', 'ativa']


class AdicionalInline(admin.TabularInline):
    model = Adicional
    extra = 1


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'categoria', 'preco', 'disponivel', 'destaque']
    list_filter = ['loja', 'categoria', 'disponivel']
    inlines = [AdicionalInline]


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ['nome_produto', 'preco_unitario', 'quantidade', 'subtotal']


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['numero', 'loja', 'nome_cliente', 'status', 'total', 'criado_em']
    list_filter = ['loja', 'status', 'forma_pagamento']
    inlines = [ItemPedidoInline]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nome', 'telefone', 'loja', 'quantidade_pedidos', 'valor_total_gasto']

from decimal import Decimal

from django.db import models
from django.utils import timezone

from cardapio.models import Adicional, Produto
from clientes.models import Cliente
from lojas.models import Loja


class Pedido(models.Model):
    STATUS_RECEBIDO = 'recebido'
    STATUS_ACEITO = 'aceito'
    STATUS_PREPARO = 'preparo'
    STATUS_ENTREGA = 'entrega'
    STATUS_ENTREGUE = 'entregue'
    STATUS_CANCELADO = 'cancelado'

    STATUS_CHOICES = [
        (STATUS_RECEBIDO, '🟡 Pedido recebido'),
        (STATUS_ACEITO, '🔵 Pedido aceito'),
        (STATUS_PREPARO, '🟠 Em preparo'),
        (STATUS_ENTREGA, '🛵 Saiu para entrega'),
        (STATUS_ENTREGUE, '✅ Entregue'),
        (STATUS_CANCELADO, '❌ Cancelado'),
    ]

    PAGAMENTO_DINHEIRO = 'dinheiro'
    PAGAMENTO_PIX = 'pix'
    PAGAMENTO_CARTAO = 'cartao'

    PAGAMENTO_CHOICES = [
        (PAGAMENTO_DINHEIRO, 'Dinheiro'),
        (PAGAMENTO_PIX, 'PIX'),
        (PAGAMENTO_CARTAO, 'Cartão'),
    ]

    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='pedidos')
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True, related_name='pedidos')
    numero = models.PositiveIntegerField('Número do pedido')
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default=STATUS_RECEBIDO)

    # Dados do cliente no momento do pedido
    nome_cliente = models.CharField('Nome', max_length=200)
    telefone_cliente = models.CharField('Telefone', max_length=20)
    endereco_cliente = models.CharField('Endereço', max_length=300)
    numero_cliente = models.CharField('Número', max_length=20, blank=True)
    complemento_cliente = models.CharField('Complemento', max_length=200, blank=True)

    forma_pagamento = models.CharField('Forma de pagamento', max_length=20, choices=PAGAMENTO_CHOICES)
    troco_para = models.DecimalField('Troco para', max_digits=8, decimal_places=2, null=True, blank=True)
    observacoes = models.TextField('Observações', blank=True)

    subtotal = models.DecimalField('Subtotal', max_digits=10, decimal_places=2, default=0)
    taxa_entrega = models.DecimalField('Taxa de entrega', max_digits=8, decimal_places=2, default=0)
    total = models.DecimalField('Total', max_digits=10, decimal_places=2, default=0)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-criado_em']
        unique_together = ['loja', 'numero']

    def __str__(self):
        return f'Pedido #{self.numero} - {self.nome_cliente}'

    def save(self, *args, **kwargs):
        if not self.numero:
            ultimo = Pedido.objects.filter(loja=self.loja).order_by('-numero').first()
            self.numero = (ultimo.numero + 1) if ultimo else 1
        super().save(*args, **kwargs)

    @property
    def endereco_completo(self):
        partes = [self.endereco_cliente, self.numero_cliente]
        if self.complemento_cliente:
            partes.append(self.complemento_cliente)
        return ', '.join(filter(None, partes))

    @property
    def telefone_limpo(self):
        return ''.join(filter(str.isdigit, self.telefone_cliente or ''))

    @property
    def is_hoje(self):
        return self.criado_em.date() == timezone.localdate()

    @property
    def status_em_andamento(self):
        return self.status in [self.STATUS_RECEBIDO, self.STATUS_ACEITO, self.STATUS_PREPARO, self.STATUS_ENTREGA]


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Produto, on_delete=models.SET_NULL, null=True)
    nome_produto = models.CharField('Nome do produto', max_length=200)
    preco_unitario = models.DecimalField('Preço unitário', max_digits=8, decimal_places=2)
    quantidade = models.PositiveIntegerField('Quantidade', default=1)
    observacao = models.TextField('Observação', blank=True)
    subtotal = models.DecimalField('Subtotal', max_digits=10, decimal_places=2, default=0)

    class Meta:
        verbose_name = 'Item do pedido'
        verbose_name_plural = 'Itens do pedido'

    def __str__(self):
        return f'{self.quantidade}x {self.nome_produto}'

    def calcular_subtotal(self):
        adicionais_total = sum(a.valor for a in self.adicionais.all())
        self.subtotal = (self.preco_unitario + adicionais_total) * self.quantidade
        return self.subtotal


class ItemPedidoAdicional(models.Model):
    item = models.ForeignKey(ItemPedido, on_delete=models.CASCADE, related_name='adicionais')
    nome = models.CharField('Nome', max_length=100)
    valor = models.DecimalField('Valor', max_digits=8, decimal_places=2, default=0)

    class Meta:
        verbose_name = 'Adicional do item'
        verbose_name_plural = 'Adicionais do item'

    def __str__(self):
        return f'{self.nome} (+R$ {self.valor})'

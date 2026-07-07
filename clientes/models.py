from django.db import models

from lojas.models import Loja


class Cliente(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='clientes')
    nome = models.CharField('Nome', max_length=200)
    telefone = models.CharField('Telefone', max_length=20)
    endereco = models.CharField('Endereço', max_length=300, blank=True)
    numero = models.CharField('Número', max_length=20, blank=True)
    complemento = models.CharField('Complemento', max_length=200, blank=True)
    quantidade_pedidos = models.PositiveIntegerField('Quantidade de pedidos', default=0)
    ultimo_pedido = models.DateTimeField('Último pedido', null=True, blank=True)
    valor_total_gasto = models.DecimalField('Valor total gasto', max_digits=10, decimal_places=2, default=0)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['-ultimo_pedido']
        unique_together = ['loja', 'telefone']

    def __str__(self):
        return f'{self.nome} ({self.telefone})'

    @property
    def endereco_completo(self):
        partes = [self.endereco, self.numero]
        if self.complemento:
            partes.append(self.complemento)
        return ', '.join(filter(None, partes))

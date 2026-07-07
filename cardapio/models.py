from django.db import models

from lojas.models import Loja


class Categoria(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='categorias')
    nome = models.CharField('Nome', max_length=100)
    ordem = models.PositiveIntegerField('Ordem', default=0)
    ativa = models.BooleanField('Ativa', default=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Categoria'
        verbose_name_plural = 'Categorias'
        ordering = ['ordem', 'nome']
        unique_together = ['loja', 'nome']

    def __str__(self):
        return f'{self.nome} ({self.loja.nome})'


class Produto(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='produtos')
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='produtos')
    nome = models.CharField('Nome', max_length=200)
    descricao = models.TextField('Descrição', blank=True)
    preco = models.DecimalField('Preço', max_digits=8, decimal_places=2)
    preco_promocional = models.DecimalField('Preço promocional', max_digits=8, decimal_places=2, null=True, blank=True)
    imagem = models.ImageField('Imagem', upload_to='produtos/', blank=True, null=True)
    destaque = models.BooleanField('Destaque', default=False)
    disponivel = models.BooleanField('Disponível', default=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Produto'
        verbose_name_plural = 'Produtos'
        ordering = ['ordem', 'nome']

    def __str__(self):
        return self.nome

    @property
    def preco_final(self):
        if self.preco_promocional and self.preco_promocional < self.preco:
            return self.preco_promocional
        return self.preco

    @property
    def em_promocao(self):
        return self.preco_promocional and self.preco_promocional < self.preco


class Adicional(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='adicionais')
    nome = models.CharField('Nome', max_length=100)
    valor = models.DecimalField('Valor', max_digits=8, decimal_places=2, default=0)
    obrigatorio = models.BooleanField('Obrigatório', default=False)
    ativo = models.BooleanField('Ativo', default=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        verbose_name = 'Adicional'
        verbose_name_plural = 'Adicionais'
        ordering = ['ordem', 'nome']

    def __str__(self):
        return f'{self.nome} (+R$ {self.valor})'

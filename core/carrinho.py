import json
from decimal import Decimal

from django.contrib import messages
from django.shortcuts import redirect


class CarrinhoService:
    """Gerencia o carrinho de compras na sessão."""

    SESSION_KEY = 'carrinho'

    def __init__(self, request, loja_slug):
        self.request = request
        self.loja_slug = loja_slug
        self.session_key = f'{self.SESSION_KEY}_{loja_slug}'

    def _get_carrinho(self):
        return self.request.session.get(self.session_key, {'itens': []})

    def _save(self, carrinho):
        self.request.session[self.session_key] = carrinho
        self.request.session.modified = True

    def get_itens(self):
        return self._get_carrinho()['itens']

    def contar_itens(self):
        return sum(item['quantidade'] for item in self.get_itens())

    def adicionar(self, produto, quantidade=1, adicionais=None, observacao=''):
        from cardapio.models import Produto
        produto = Produto.objects.get(pk=produto.pk)
        carrinho = self._get_carrinho()
        adicionais = adicionais or []

        adicionais_data = []
        for ad in adicionais:
            adicionais_data.append({
                'id': ad.id,
                'nome': ad.nome,
                'valor': str(ad.valor),
            })

        item_existente = None
        for item in carrinho['itens']:
            if (item['produto_id'] == produto.id and
                    item['adicionais'] == adicionais_data and
                    item.get('observacao', '') == observacao):
                item_existente = item
                break

        if item_existente:
            item_existente['quantidade'] += quantidade
        else:
            carrinho['itens'].append({
                'produto_id': produto.id,
                'nome': produto.nome,
                'preco': str(produto.preco_final),
                'quantidade': quantidade,
                'adicionais': adicionais_data,
                'observacao': observacao,
            })

        self._save(carrinho)
        return True

    def atualizar_quantidade(self, index, quantidade):
        carrinho = self._get_carrinho()
        if 0 <= index < len(carrinho['itens']):
            if quantidade <= 0:
                carrinho['itens'].pop(index)
            else:
                carrinho['itens'][index]['quantidade'] = quantidade
            self._save(carrinho)
            return True
        return False

    def remover(self, index):
        carrinho = self._get_carrinho()
        if 0 <= index < len(carrinho['itens']):
            carrinho['itens'].pop(index)
            self._save(carrinho)
            return True
        return False

    def limpar(self):
        self._save({'itens': []})

    def calcular_subtotal(self):
        total = Decimal('0')
        for item in self.get_itens():
            preco = Decimal(item['preco'])
            adicionais_total = sum(Decimal(a['valor']) for a in item['adicionais'])
            total += (preco + adicionais_total) * item['quantidade']
        return total

    def calcular_total(self, taxa_entrega):
        return self.calcular_subtotal() + Decimal(str(taxa_entrega))

    def to_json(self):
        return json.dumps(self.get_itens())

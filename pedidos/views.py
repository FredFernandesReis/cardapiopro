
from decimal import Decimal

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from cardapio.models import Produto, Adicional
from clientes.models import Cliente
from core.carrinho import CarrinhoService
from core.whatsapp import gerar_whatsapp_pedido, notificar_status_pedido
from lojas.models import Loja
from lojas.planos import mensagem_upgrade_pro, whatsapp_suporte_url
from pedidos.models import Pedido, ItemPedido, ItemPedidoAdicional
from notificacoes.services import enviar_push_novo_pedido


def _serializar_pedido(pedido):
    return {
        'id': pedido.id,
        'numero': pedido.numero,
        'status': pedido.status,
        'status_display': pedido.get_status_display(),
        'nome_cliente': pedido.nome_cliente,
        'telefone_cliente': pedido.telefone_cliente,
        'total': str(pedido.total),
        'criado_em': pedido.criado_em.strftime('%d/%m/%Y %H:%M'),
        'forma_pagamento': pedido.get_forma_pagamento_display(),
    }


def _notificar_websocket(loja_id, event_type, pedido):
    channel_layer = get_channel_layer()
    if channel_layer:
        async_to_sync(channel_layer.group_send)(
            f'pedidos_loja_{loja_id}',
            {
                'type': event_type,
                'pedido': _serializar_pedido(pedido),
            },
        )


def _get_loja(request):
    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        if loja_id:
            return Loja.objects.get(pk=loja_id)
    elif perfil and perfil.loja:
        return perfil.loja
    return None


# --- Painel de Pedidos ---

def pedidos_painel(request):
    if not request.user.is_authenticated:
        return redirect('login')

    loja = _get_loja(request)
    if not loja:
        return redirect('superadmin_lojas')

    pedidos = Pedido.objects.filter(
        loja=loja
    ).prefetch_related('itens__adicionais')

    return render(request, 'pedidos/painel.html', {
        'loja': loja,
        'pedidos': pedidos,
        'status_choices': Pedido.STATUS_CHOICES,
    })


@require_POST
def pedido_atualizar_status(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Não autenticado'}, status=401)

    loja = _get_loja(request)
    pedido = get_object_or_404(Pedido, pk=pk, loja=loja)
    novo_status = request.POST.get('status')

    if novo_status in dict(Pedido.STATUS_CHOICES):
        pedido.status = novo_status
        pedido.save()

        whatsapp_result = notificar_status_pedido(pedido)
        _notificar_websocket(loja.id, 'status_atualizado', pedido)

        response_data = {
            'success': True,
            'pedido': _serializar_pedido(pedido),
        }

        if whatsapp_result:
            response_data['whatsapp'] = whatsapp_result
            response_data['whatsapp_url'] = whatsapp_result['url']

        return JsonResponse(response_data)

    return JsonResponse({'error': 'Status inválido'}, status=400)


def pedido_detalhe(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

    loja = _get_loja(request)
    pedido = get_object_or_404(Pedido, pk=pk, loja=loja)

    return render(request, 'pedidos/detalhe.html', {
        'pedido': pedido,
        'loja': loja,
    })


# --- Cardápio Público ---

def _get_loja_publica(slug):
    return get_object_or_404(Loja, slug=slug, ativa=True)


def _render_plano_expirado(request, loja):
    from lojas.planos import WHATSAPP_SUPORTE_FORMATADO

    return render(request, 'pedidos/plano_expirado.html', {
        'loja': loja,
        'whatsapp_suporte': WHATSAPP_SUPORTE_FORMATADO,
        'whatsapp_upgrade_url': whatsapp_suporte_url(
            mensagem_upgrade_pro(loja.nome)
        ),
    })


def cardapio_publico(request, slug):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return _render_plano_expirado(request, loja)

    categorias = loja.categorias.filter(
        ativa=True
    ).prefetch_related('produtos__adicionais')

    produtos_destaque = loja.produtos.filter(
        destaque=True,
        disponivel=True,
    )

    busca = request.GET.get('q', '').strip()

    if busca:
        produtos_busca = loja.produtos.filter(
            disponivel=True,
            nome__icontains=busca,
        )
    else:
        produtos_busca = None

    carrinho = CarrinhoService(request, slug)

    return render(request, 'pedidos/cardapio_publico.html', {
        'loja': loja,
        'categorias': categorias,
        'produtos_destaque': produtos_destaque,
        'produtos_busca': produtos_busca,
        'busca': busca,
        'carrinho_count': carrinho.contar_itens(),
        'carrinho_subtotal': carrinho.calcular_subtotal(),
    })


def produto_detalhe_publico(request, slug, produto_id):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return _render_plano_expirado(request, loja)

    produto = get_object_or_404(
        Produto,
        pk=produto_id,
        loja=loja,
        disponivel=True,
    )

    adicionais = produto.adicionais.filter(ativo=True)

    return render(request, 'pedidos/produto_detalhe.html', {
        'loja': loja,
        'produto': produto,
        'adicionais': adicionais,
    })


# --- Carrinho API ---

@require_POST
def carrinho_adicionar(request, slug):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return JsonResponse({
            'error': 'Cardápio indisponível no momento.'
        }, status=403)

    produto = get_object_or_404(
        Produto,
        pk=request.POST.get('produto_id'),
        loja=loja,
    )

    quantidade = int(request.POST.get('quantidade', 1))
    observacao = request.POST.get('observacao', '')

    adicionais_ids = request.POST.getlist('adicionais')
    adicionais = list(
        Adicional.objects.filter(
            pk__in=adicionais_ids,
            produto=produto,
        )
    )

    obrigatorios = produto.adicionais.filter(
        obrigatorio=True,
        ativo=True,
    )

    for ob in obrigatorios:
        if ob.id not in [a.id for a in adicionais]:
            return JsonResponse({
                'error': f'Selecione: {ob.nome}'
            }, status=400)

    carrinho = CarrinhoService(request, slug)
    carrinho.adicionar(
        produto,
        quantidade,
        adicionais,
        observacao,
    )

    return JsonResponse({
        'success': True,
        'count': carrinho.contar_itens(),
        'subtotal': str(carrinho.calcular_subtotal()),
    })


@require_POST
def carrinho_atualizar(request, slug):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return JsonResponse({
            'error': 'Cardápio indisponível no momento.'
        }, status=403)

    carrinho = CarrinhoService(request, slug)
    index = int(request.POST.get('index', 0))
    quantidade = int(request.POST.get('quantidade', 1))

    carrinho.atualizar_quantidade(index, quantidade)

    return JsonResponse({
        'success': True,
        'count': carrinho.contar_itens(),
        'subtotal': str(carrinho.calcular_subtotal()),
        'total': str(carrinho.calcular_total(loja.taxa_entrega)),
        'itens': carrinho.get_itens(),
    })


@require_POST
def carrinho_remover(request, slug):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return JsonResponse({
            'error': 'Cardápio indisponível no momento.'
        }, status=403)

    carrinho = CarrinhoService(request, slug)
    index = int(request.POST.get('index', 0))

    carrinho.remover(index)

    return JsonResponse({
        'success': True,
        'count': carrinho.contar_itens(),
        'subtotal': str(carrinho.calcular_subtotal()),
        'itens': carrinho.get_itens(),
    })


def carrinho_ver(request, slug):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return _render_plano_expirado(request, loja)

    carrinho = CarrinhoService(request, slug)

    return render(request, 'pedidos/carrinho.html', {
        'loja': loja,
        'itens': carrinho.get_itens(),
        'subtotal': carrinho.calcular_subtotal(),
        'taxa_entrega': loja.taxa_entrega,
        'total': carrinho.calcular_total(loja.taxa_entrega),
        'pedido_minimo': loja.pedido_minimo,
    })


def checkout_view(request, slug):
    loja = _get_loja_publica(slug)

    if loja.plano_expirado:
        return _render_plano_expirado(request, loja)

    carrinho = CarrinhoService(request, slug)
    itens = carrinho.get_itens()

    if not itens:
        messages.warning(request, 'Seu carrinho está vazio.')
        return redirect('cardapio_publico', slug=slug)

    subtotal = carrinho.calcular_subtotal()
    total = carrinho.calcular_total(loja.taxa_entrega)

    if loja.status == Loja.STATUS_FECHADO:
        messages.error(request, 'A loja está fechada no momento.')
        return redirect('cardapio_publico', slug=slug)

    if subtotal < loja.pedido_minimo:
        messages.error(
            request,
            f'Pedido mínimo: R$ {loja.pedido_minimo:.2f}',
        )
        return redirect('carrinho_ver', slug=slug)

    if request.method == 'POST':
        with transaction.atomic():
            pedido = Pedido.objects.create(
                loja=loja,
                nome_cliente=request.POST.get('nome'),
                telefone_cliente=request.POST.get('telefone'),
                endereco_cliente=request.POST.get('endereco'),
                numero_cliente=request.POST.get('numero', ''),
                complemento_cliente=request.POST.get('complemento', ''),
                forma_pagamento=request.POST.get('forma_pagamento'),
                troco_para=request.POST.get('troco_para') or None,
                observacoes=request.POST.get('observacoes', ''),
                subtotal=subtotal,
                taxa_entrega=loja.taxa_entrega,
                total=total,
            )

            for item_data in itens:
                item = ItemPedido.objects.create(
                    pedido=pedido,
                    produto_id=item_data['produto_id'],
                    nome_produto=item_data['nome'],
                    preco_unitario=Decimal(item_data['preco']),
                    quantidade=item_data['quantidade'],
                    observacao=item_data.get('observacao', ''),
                )

                for ad in item_data['adicionais']:
                    ItemPedidoAdicional.objects.create(
                        item=item,
                        nome=ad['nome'],
                        valor=Decimal(ad['valor']),
                    )

                item.calcular_subtotal()
                item.save()

            cliente, created = Cliente.objects.get_or_create(
                loja=loja,
                telefone=request.POST.get('telefone'),
                defaults={
                    'nome': request.POST.get('nome'),
                    'endereco': request.POST.get('endereco'),
                    'numero': request.POST.get('numero', ''),
                    'complemento': request.POST.get('complemento', ''),
                },
            )

            if not created:
                cliente.nome = request.POST.get('nome')
                cliente.endereco = request.POST.get('endereco')
                cliente.numero = request.POST.get('numero', '')
                cliente.complemento = request.POST.get('complemento', '')

            cliente.quantidade_pedidos += 1
            cliente.ultimo_pedido = timezone.now()
            cliente.valor_total_gasto += total
            cliente.save()

            pedido.cliente = cliente
            pedido.save()

            carrinho.limpar()

            whatsapp_pedido = gerar_whatsapp_pedido(pedido)

            _notificar_websocket(
                loja.id,
                'novo_pedido',
                pedido,
            )

            transaction.on_commit(
                lambda pedido_id=pedido.id: enviar_push_novo_pedido(
                    pedido_id
                )
            )

            return render(request, 'pedidos/pedido_confirmado.html', {
                'loja': loja,
                'pedido': pedido,
                'whatsapp_pedido': whatsapp_pedido,
            })

    return render(request, 'pedidos/checkout.html', {
        'loja': loja,
        'itens': itens,
        'subtotal': subtotal,
        'taxa_entrega': loja.taxa_entrega,
        'total': total,
    })

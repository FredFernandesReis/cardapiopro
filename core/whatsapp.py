from urllib.parse import quote

from django.conf import settings


def _formatar_telefone(telefone):
    telefone_limpo = ''.join(filter(str.isdigit, telefone or ''))
    if telefone_limpo.startswith('0'):
        telefone_limpo = telefone_limpo[1:]
    if not telefone_limpo.startswith('55'):
        telefone_limpo = '55' + telefone_limpo
    return telefone_limpo


def montar_mensagem(pedido, texto):
    """Substitui variáveis na mensagem."""
    return (
        texto
        .replace('{nome}', pedido.nome_cliente)
        .replace('{pedido}', str(pedido.numero))
        .replace('{loja}', pedido.loja.nome)
        .replace('{total}', f'R$ {pedido.total:.2f}')
        .replace('{status}', pedido.get_status_display())
    )


def gerar_url_whatsapp(telefone, mensagem):
    """Gera link wa.me com mensagem pré-preenchida."""
    telefone_limpo = _formatar_telefone(telefone)
    return f'https://wa.me/{telefone_limpo}?text={quote(mensagem)}'


def gerar_whatsapp_pedido(pedido):
    """Cria um link para o cliente encaminhar o pedido ao WhatsApp da loja."""
    telefone = pedido.loja.whatsapp
    if not ''.join(filter(str.isdigit, telefone or '')):
        return None

    def formatar_valor(valor):
        return f'R$ {valor:.2f}'.replace('.', ',')

    linhas = [
        f'🍔 *NOVO PEDIDO #{pedido.numero}*',
        f'🏪 *Loja:* {pedido.loja.nome}',
        '',
        f'👤 *Cliente:* {pedido.nome_cliente}',
        f'📞 *Telefone:* {pedido.telefone_cliente}',
        f'📍 *Endereço:* {pedido.endereco_completo}',
        '',
        '🛒 *Itens do pedido:*',
    ]

    for item in pedido.itens.all():
        linhas.append(
            f'• {item.quantidade}x {item.nome_produto} — '
            f'{formatar_valor(item.subtotal)}'
        )
        for adicional in item.adicionais.all():
            linhas.append(f'  + {adicional.nome} ({formatar_valor(adicional.valor)})')
        if item.observacao:
            linhas.append(f'  _Observação: {item.observacao}_')

    linhas.extend([
        '',
        f'🧾 *Subtotal:* {formatar_valor(pedido.subtotal)}',
        f'🛵 *Taxa de entrega:* {formatar_valor(pedido.taxa_entrega)}',
        f'💰 *Total:* {formatar_valor(pedido.total)}',
        f'💳 *Pagamento:* {pedido.get_forma_pagamento_display()}',
    ])

    if pedido.troco_para:
        linhas.append(f'💵 *Troco para:* {formatar_valor(pedido.troco_para)}')
    if pedido.observacoes:
        linhas.extend(['', f'📝 *Observações do pedido:* {pedido.observacoes}'])

    linhas.extend(['', 'Fiz este pedido pelo cardápio online. Aguardo a confirmação da loja.'])
    mensagem = '\n'.join(linhas)

    return {
        'url': gerar_url_whatsapp(telefone, mensagem),
        'mensagem': mensagem,
        'telefone': telefone,
    }


def enviar_via_api(telefone, mensagem):
    """
    Envio automático via Evolution API (opcional).
    Configure no .env:
      WHATSAPP_API_URL=https://sua-api.com
      WHATSAPP_API_TOKEN=seu-token
      WHATSAPP_INSTANCE=sua-instancia
    """
    api_url = getattr(settings, 'WHATSAPP_API_URL', '')
    api_token = getattr(settings, 'WHATSAPP_API_TOKEN', '')
    instance = getattr(settings, 'WHATSAPP_INSTANCE', '')

    if not all([api_url, api_token, instance]):
        return False, None

    try:
        import urllib.request
        import json

        telefone_limpo = _formatar_telefone(telefone)
        url = f'{api_url.rstrip("/")}/message/sendText/{instance}'
        payload = json.dumps({
            'number': telefone_limpo,
            'text': mensagem,
        }).encode('utf-8')

        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                'Content-Type': 'application/json',
                'apikey': api_token,
            },
            method='POST',
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status in (200, 201):
                return True, 'api'
    except Exception:
        pass

    return False, None


def notificar_status_pedido(pedido):
    """
    Notifica cliente sobre mudança de status do pedido.

    Modo 1 (padrão): retorna link wa.me — abre WhatsApp com mensagem pronta.
    Modo 2 (API): se WHATSAPP_API_* estiver configurado, envia automaticamente.

    Retorna dict com url, mensagem, enviado_automatico.
    """
    from lojas.models import MensagemWhatsApp

    try:
        msg_config = MensagemWhatsApp.objects.get(
            loja=pedido.loja,
            status=pedido.status,
            ativa=True,
        )
    except MensagemWhatsApp.DoesNotExist:
        return None

    mensagem = montar_mensagem(pedido, msg_config.mensagem)
    telefone = pedido.telefone_cliente

    enviado, modo = enviar_via_api(telefone, mensagem)
    url = gerar_url_whatsapp(telefone, mensagem)

    return {
        'url': url,
        'mensagem': mensagem,
        'telefone': telefone,
        'enviado_automatico': enviado,
        'modo': modo or 'link',
    }

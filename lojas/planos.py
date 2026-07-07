"""Constantes e helpers de planos CardápioPro."""

from decimal import Decimal

PLANO_GRATIS = 'gratis'
PLANO_PRO = 'pro'

PLANO_CHOICES = [
    (PLANO_GRATIS, 'Grátis (teste)'),
    (PLANO_PRO, 'Pro'),
]

TRIAL_DIAS = 5
PRO_DIAS_PADRAO = 30

PLANO_PRO_PRECO_ORIGINAL = Decimal('180.00')
PLANO_PRO_PRECO = Decimal('79.99')

WHATSAPP_SUPORTE = '31982435468'
WHATSAPP_SUPORTE_FORMATADO = '(31) 98243-5468'


def whatsapp_suporte_url(mensagem=''):
    numero = f'55{WHATSAPP_SUPORTE}'
    if mensagem:
        from urllib.parse import quote
        return f'https://wa.me/{numero}?text={quote(mensagem)}'
    return f'https://wa.me/{numero}'


def mensagem_upgrade_pro(nome_loja):
    return (
        f'Olá! Quero fazer upgrade para o Plano Pro do CardápioPro.\n'
        f'Loja: {nome_loja}\n'
        f'Valor: R$ {PLANO_PRO_PRECO:.2f}/mês'
    )

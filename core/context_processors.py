def loja_context(request):
    """Context processor para loja ativa no painel."""
    loja = getattr(request, 'loja', None)
    if loja is None and request.user.is_authenticated:
        perfil = getattr(request.user, 'perfil', None)
        if perfil and perfil.loja:
            loja = perfil.loja
        elif perfil and perfil.is_super_admin:
            loja_id = request.session.get('loja_ativa_id')
            if loja_id:
                from lojas.models import Loja
                try:
                    loja = Loja.objects.get(pk=loja_id)
                except Loja.DoesNotExist:
                    loja = None

    from lojas.planos import (
        PLANO_PRO_PRECO,
        PLANO_PRO_PRECO_ORIGINAL,
        TRIAL_DIAS,
        WHATSAPP_SUPORTE_FORMATADO,
        mensagem_upgrade_pro,
        whatsapp_suporte_url,
    )

    plano_info = None
    if loja:
        plano_info = {
            'plano': loja.plano,
            'plano_display': loja.get_plano_display(),
            'plano_display_curto': loja.plano_display_curto,
            'assinatura_ativa': loja.assinatura_ativa,
            'plano_expirado': loja.plano_expirado,
            'dias_restantes': loja.dias_restantes_plano,
            'expira_em': loja.plano_expira_em,
            'whatsapp_suporte': WHATSAPP_SUPORTE_FORMATADO,
            'whatsapp_upgrade_url': whatsapp_suporte_url(
                mensagem_upgrade_pro(loja.nome) if loja.nome else ''
            ),
            'preco_pro': PLANO_PRO_PRECO,
            'preco_pro_original': PLANO_PRO_PRECO_ORIGINAL,
            'trial_dias': TRIAL_DIAS,
        }

    return {
        'loja_ativa': loja,
        'plano_info': plano_info,
    }

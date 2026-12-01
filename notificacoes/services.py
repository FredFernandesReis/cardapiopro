
import json
import logging

from django.conf import settings

from pywebpush import WebPushException, webpush

from .models import InscricaoPush


logger = logging.getLogger(__name__)


def enviar_push_novo_pedido(pedido_id):
    """
    Envia uma notificação Push para todos os dispositivos ativos
    cadastrados na loja do pedido.
    """
    from pedidos.models import Pedido

    try:
        pedido = Pedido.objects.select_related('loja').get(pk=pedido_id)
    except Pedido.DoesNotExist:
        logger.warning("Pedido %s não encontrado para envio Push.", pedido_id)
        return

    if not settings.VAPID_PRIVATE_KEY:
        logger.error("Chave privada VAPID não configurada.")
        return

    inscricoes = InscricaoPush.objects.filter(
        loja=pedido.loja,
        ativo=True,
    )

    dados = {
        "title": "Novo pedido recebido!",
        "body": (
            f"Pedido #{pedido.numero} - "
            f"R$ {pedido.total}"
        ),
        "url": "/painel/pedidos/",
        "tag": f"pedido-{pedido.id}",
    }

    for inscricao in inscricoes:
        try:
            webpush(
                subscription_info={
                    "endpoint": inscricao.endpoint,
                    "keys": {
                        "p256dh": inscricao.p256dh,
                        "auth": inscricao.auth,
                    },
                },
                data=json.dumps(dados, ensure_ascii=False),
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims=settings.VAPID_CLAIMS,
                ttl=60,
            )

        except WebPushException as erro:
            status_code = getattr(
                getattr(erro, "response", None),
                "status_code",
                None,
            )

            logger.warning(
                "Falha no Push da inscrição %s: %s",
                inscricao.id,
                erro,
            )

            if status_code in (404, 410):
                inscricao.ativo = False
                inscricao.save(update_fields=["ativo", "atualizado_em"])

        except Exception:
            logger.exception(
                "Erro inesperado ao enviar Push para inscrição %s.",
                inscricao.id,
            )

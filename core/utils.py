from django.db.models import Sum
from django.utils import timezone


def get_dashboard_stats(loja):
    """Retorna estatísticas do dashboard para uma loja."""
    from pedidos.models import Pedido

    hoje = timezone.localdate()
    pedidos_hoje = Pedido.objects.filter(loja=loja, criado_em__date=hoje)

    return {
        'pedidos_hoje': pedidos_hoje.count(),
        'pedidos_andamento': Pedido.objects.filter(
            loja=loja,
            status__in=[
                Pedido.STATUS_RECEBIDO,
                Pedido.STATUS_ACEITO,
                Pedido.STATUS_PREPARO,
                Pedido.STATUS_ENTREGA,
            ],
        ).count(),
        'pedidos_entregues': pedidos_hoje.filter(status=Pedido.STATUS_ENTREGUE).count(),
        'faturamento_dia': pedidos_hoje.filter(
            status=Pedido.STATUS_ENTREGUE,
        ).aggregate(total=Sum('total'))['total'] or 0,
        'ultimos_pedidos': Pedido.objects.filter(loja=loja)[:10],
    }


import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from django.conf import settings
from django.http import HttpResponse
from pathlib import Path

from lojas.models import Loja
from .models import InscricaoPush


def obter_loja_usuario(request):
    perfil = getattr(request.user, 'perfil', None)

    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        if loja_id:
            return Loja.objects.filter(pk=loja_id).first()
        return None

    if perfil and perfil.loja:
        return perfil.loja

    return None


@login_required
@require_POST
def inscrever_push(request):
    loja = obter_loja_usuario(request)

    if not loja:
        return JsonResponse({
            'sucesso': False,
            'erro': 'Nenhuma loja selecionada.'
        }, status=403)

    try:
        dados = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            'sucesso': False,
            'erro': 'Dados inválidos.'
        }, status=400)

    subscription = dados.get('subscription', {})
    keys = subscription.get('keys', {}) if isinstance(subscription, dict) else {}

    endpoint = subscription.get('endpoint') if isinstance(subscription, dict) else None
    p256dh = keys.get('p256dh') if isinstance(keys, dict) else None
    auth = keys.get('auth') if isinstance(keys, dict) else None

    if not all(isinstance(valor, str) and valor.strip()
               for valor in (endpoint, p256dh, auth)):
        return JsonResponse({
            'sucesso': False,
            'erro': 'Inscrição incompleta.'
        }, status=400)

    InscricaoPush.objects.update_or_create(
        endpoint=endpoint,
        defaults={
            'loja': loja,
            'usuario': request.user,
            'p256dh': p256dh,
            'auth': auth,
            'ativo': True,
        }
    )

    return JsonResponse({
        'sucesso': True,
        'mensagem': 'Dispositivo cadastrado para receber notificações.'
    })


@login_required
@require_POST
def cancelar_push(request):
    loja = obter_loja_usuario(request)

    if not loja:
        return JsonResponse({
            'sucesso': False,
            'erro': 'Nenhuma loja selecionada.'
        }, status=403)

    try:
        dados = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            'sucesso': False,
            'erro': 'Dados inválidos.'
        }, status=400)

    endpoint = dados.get('endpoint')

    if not isinstance(endpoint, str) or not endpoint.strip():
        return JsonResponse({
            'sucesso': False,
            'erro': 'Endpoint não informado.'
        }, status=400)

    InscricaoPush.objects.filter(
        endpoint=endpoint,
        loja=loja
    ).update(ativo=False)

    return JsonResponse({
        'sucesso': True,
        'mensagem': 'Notificações desativadas neste dispositivo.'
    })


def service_worker(request):
    arquivo = Path(settings.BASE_DIR) / 'static' / 'service-worker.js'

    if not arquivo.exists():
        return HttpResponse(
            'Service Worker não encontrado.',
            status=404
        )

    resposta = HttpResponse(
        arquivo.read_text(encoding='utf-8'),
        content_type='application/javascript'
    )

    resposta['Service-Worker-Allowed'] = '/'
    resposta['Cache-Control'] = 'no-cache'

    return resposta
"""Middleware para facilitar testes com ngrok em desenvolvimento."""
from django.conf import settings


def _adicionar_origem(origem):
    """Adiciona origem à lista CSRF de forma segura."""
    if not origem:
        return
    origens = list(settings.CSRF_TRUSTED_ORIGINS)
    if origem not in origens:
        origens.append(origem)
        settings.CSRF_TRUSTED_ORIGINS = origens


class NgrokCsrfMiddleware:
    """
    Aceita automaticamente domínios ngrok no CSRF.
    Necessário porque a URL do ngrok muda a cada sessão (plano gratuito).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host()

        # Detecta ngrok pelo Host, Origin ou Referer
        urls_verificar = [
            host,
            request.META.get('HTTP_ORIGIN', ''),
            request.META.get('HTTP_REFERER', ''),
            request.META.get('HTTP_X_FORWARDED_HOST', ''),
        ]

        is_ngrok = any('ngrok' in (u or '') for u in urls_verificar)

        if is_ngrok or settings.DEBUG:
            # Registra origens a partir do host da requisição
            host_limpo = host.split(':')[0]
            if 'ngrok' in host_limpo:
                _adicionar_origem(f'https://{host_limpo}')
                _adicionar_origem(f'http://{host_limpo}')
                if ':' in host:
                    _adicionar_origem(f'https://{host}')
                    _adicionar_origem(f'http://{host}')

            # Registra a partir do Origin/Referer
            for url in (request.META.get('HTTP_ORIGIN', ''), request.META.get('HTTP_REFERER', '')):
                if url and 'ngrok' in url:
                    partes = url.split('/')
                    if len(partes) >= 3:
                        _adicionar_origem(f'{partes[0]}//{partes[2]}')

        return self.get_response(request)

import io

import qrcode
from django.conf import settings


def gerar_qrcode(loja, request=None):
    """Gera QR Code PNG para o cardápio da loja."""
    if request:
        url = request.build_absolute_uri(loja.url_cardapio)
    else:
        base = getattr(settings, 'SITE_URL', 'http://localhost:8000')
        url = f'{base.rstrip("/")}{loja.url_cardapio}'

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white')
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer, url

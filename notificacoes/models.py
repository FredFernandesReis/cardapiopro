
from django.conf import settings
from django.db import models
from lojas.models import Loja


class InscricaoPush(models.Model):
    loja = models.ForeignKey(
        Loja,
        on_delete=models.CASCADE,
        related_name='inscricoes_push'
    )

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='inscricoes_push',
        null=True,
        blank=True
    )

    endpoint = models.TextField(unique=True)
    p256dh = models.CharField(max_length=255)
    auth = models.CharField(max_length=255)

    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Inscrição de notificação'
        verbose_name_plural = 'Inscrições de notificações'
        ordering = ['-criado_em']

    def __str__(self):
        return f'Notificação da loja {self.loja_id}'

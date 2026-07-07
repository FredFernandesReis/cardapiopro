from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from lojas.models import Loja, MensagemWhatsApp, PerfilUsuario


@receiver(post_save, sender=Loja)
def criar_mensagens_padrao(sender, instance, created, **kwargs):
    if created:
        MensagemWhatsApp.criar_padrao_para_loja(instance)


@receiver(post_save, sender=User)
def criar_perfil_usuario(sender, instance, created, **kwargs):
    if created and not hasattr(instance, 'perfil'):
        PerfilUsuario.objects.create(user=instance)

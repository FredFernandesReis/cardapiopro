from datetime import timedelta

from django.db import migrations
from django.utils import timezone


def iniciar_trial_lojas_existentes(apps, schema_editor):
    Loja = apps.get_model('lojas', 'Loja')
    agora = timezone.now()
    for loja in Loja.objects.filter(plano_expira_em__isnull=True):
        loja.plano = 'gratis'
        loja.plano_expira_em = agora + timedelta(days=5)
        loja.plano_atualizado_em = agora
        loja.save(update_fields=['plano', 'plano_expira_em', 'plano_atualizado_em'])


class Migration(migrations.Migration):
    dependencies = [
        ('lojas', '0003_plano_assinatura'),
    ]

    operations = [
        migrations.RunPython(iniciar_trial_lojas_existentes, migrations.RunPython.noop),
    ]

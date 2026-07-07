from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from lojas.planos import PLANO_CHOICES, PLANO_GRATIS, PLANO_PRO


class Loja(models.Model):
    """Estabelecimento (tenant) do sistema SaaS."""

    STATUS_ABERTO = 'aberto'
    STATUS_FECHADO = 'fechado'
    STATUS_CHOICES = [
        (STATUS_ABERTO, 'Aberto'),
        (STATUS_FECHADO, 'Fechado'),
    ]

    TIPO_NEGOCIO_CHOICES = [
        ('restaurante', 'Restaurante'),
        ('hamburgueria', 'Hamburgueria'),
        ('pizzaria', 'Pizzaria'),
        ('acaiteria', 'Açaiteria'),
        ('lanchonete', 'Lanchonete'),
        ('bar', 'Bar'),
        ('doceria', 'Doceria'),
        ('marmitaria', 'Marmitaria'),
        ('outro', 'Outro'),
    ]

    nome = models.CharField('Nome', max_length=200)
    slug = models.SlugField('Slug', max_length=200, unique=True)
    tipo_negocio = models.CharField(
        'Tipo de negócio', max_length=30,
        choices=TIPO_NEGOCIO_CHOICES, default='restaurante',
    )
    descricao = models.TextField('Descrição', blank=True)
    email = models.EmailField('E-mail', blank=True)
    logo = models.ImageField('Logo', upload_to='lojas/logos/', blank=True, null=True)
    banner = models.ImageField('Banner', upload_to='lojas/banners/', blank=True, null=True)
    telefone = models.CharField('Telefone', max_length=20, blank=True)
    whatsapp = models.CharField('WhatsApp', max_length=20, blank=True)
    instagram = models.CharField('Instagram', max_length=100, blank=True)

    # Endereço completo
    cep = models.CharField('CEP', max_length=10, blank=True)
    endereco = models.CharField('Endereço', max_length=300, blank=True)
    numero_endereco = models.CharField('Número', max_length=20, blank=True)
    complemento_endereco = models.CharField('Complemento', max_length=200, blank=True)
    bairro = models.CharField('Bairro', max_length=100, blank=True)
    cidade = models.CharField('Cidade', max_length=100, blank=True)
    estado = models.CharField('Estado', max_length=2, blank=True)

    horario_funcionamento = models.TextField('Horário de funcionamento', blank=True)
    tempo_entrega_estimado = models.CharField(
        'Tempo de entrega estimado', max_length=50, blank=True,
        help_text='Ex: 30 a 50 min',
    )
    taxa_entrega = models.DecimalField('Taxa de entrega', max_digits=8, decimal_places=2, default=0)
    pedido_minimo = models.DecimalField('Pedido mínimo', max_digits=8, decimal_places=2, default=0)
    aceita_entrega = models.BooleanField('Aceita entrega', default=True)
    aceita_retirada = models.BooleanField('Aceita retirada', default=True)
    status = models.CharField('Status', max_length=10, choices=STATUS_CHOICES, default=STATUS_ABERTO)
    cor_primaria = models.CharField('Cor primária', max_length=7, default='#FF6B35')
    cor_secundaria = models.CharField('Cor secundária', max_length=7, default='#1A1A2E')
    ativa = models.BooleanField('Ativa', default=True)

    # Plano / assinatura
    plano = models.CharField(
        'Plano', max_length=10, choices=PLANO_CHOICES, default=PLANO_GRATIS,
    )
    plano_expira_em = models.DateTimeField(
        'Plano expira em', null=True, blank=True,
        help_text='Fim do teste grátis ou da assinatura Pro.',
    )
    plano_atualizado_em = models.DateTimeField('Plano atualizado em', null=True, blank=True)

    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Loja'
        verbose_name_plural = 'Lojas'
        ordering = ['nome']

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nome)
            slug = base_slug
            counter = 1
            while Loja.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def endereco_completo(self):
        partes = [self.endereco, self.numero_endereco]
        if self.complemento_endereco:
            partes.append(self.complemento_endereco)
        if self.bairro:
            partes.append(self.bairro)
        if self.cidade:
            cidade_estado = self.cidade
            if self.estado:
                cidade_estado += f' - {self.estado}'
            partes.append(cidade_estado)
        return ', '.join(filter(None, partes))

    @property
    def url_cardapio(self):
        return f'/{self.slug}/'

    @property
    def whatsapp_limpo(self):
        return ''.join(filter(str.isdigit, self.whatsapp or ''))

    @property
    def assinatura_ativa(self):
        if self.plano == PLANO_PRO:
            if self.plano_expira_em is None:
                return True
            return self.plano_expira_em > timezone.now()
        if self.plano_expira_em is None:
            return False
        return self.plano_expira_em > timezone.now()

    @property
    def plano_expirado(self):
        return not self.assinatura_ativa

    @property
    def dias_restantes_plano(self):
        if not self.plano_expira_em:
            return 0
        delta = self.plano_expira_em - timezone.now()
        return max(0, delta.days + (1 if delta.seconds > 0 else 0))

    @property
    def plano_display_curto(self):
        if self.plano == PLANO_PRO:
            return 'Pro'
        return 'Grátis'

    def ativar_plano_pro(self, dias=30):
        from datetime import timedelta
        from lojas.planos import PRO_DIAS_PADRAO

        dias = dias or PRO_DIAS_PADRAO
        self.plano = PLANO_PRO
        self.plano_expira_em = timezone.now() + timedelta(days=dias)
        self.plano_atualizado_em = timezone.now()
        self.save(update_fields=['plano', 'plano_expira_em', 'plano_atualizado_em', 'atualizada_em'])

    def iniciar_trial_gratis(self, dias=5):
        from datetime import timedelta
        from lojas.planos import TRIAL_DIAS

        self.plano = PLANO_GRATIS
        self.plano_expira_em = timezone.now() + timedelta(days=dias or TRIAL_DIAS)
        self.plano_atualizado_em = timezone.now()
        self.save(update_fields=['plano', 'plano_expira_em', 'plano_atualizado_em', 'atualizada_em'])


class PerfilUsuario(models.Model):
    """Vincula usuários às lojas."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='usuarios', null=True, blank=True)
    is_super_admin = models.BooleanField('Super administrador', default=False)

    class Meta:
        verbose_name = 'Perfil de usuário'
        verbose_name_plural = 'Perfis de usuários'

    def __str__(self):
        if self.is_super_admin:
            return f'{self.user.username} (Super Admin)'
        return f'{self.user.username} - {self.loja}'


class MensagemWhatsApp(models.Model):
    """Mensagens automáticas personalizáveis por loja."""

    STATUS_CHOICES = [
        ('recebido', 'Pedido recebido'),
        ('aceito', 'Pedido aceito'),
        ('preparo', 'Em preparo'),
        ('entrega', 'Saiu para entrega'),
        ('entregue', 'Entregue'),
        ('cancelado', 'Cancelado'),
    ]

    MENSAGENS_PADRAO = {
        'recebido': 'Olá, {nome}! Recebemos seu pedido e ele já entrou na fila de preparação.',
        'aceito': 'Seu pedido foi aceito e nossa equipe já iniciou o preparo.',
        'preparo': 'Seu pedido está sendo preparado com muito carinho.',
        'entrega': 'Seu pedido saiu para entrega e chegará em breve.',
        'entregue': 'Seu pedido foi entregue. Muito obrigado pela preferência.',
        'cancelado': 'Infelizmente seu pedido foi cancelado. Entre em contato com a loja para mais informações.',
    }

    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='mensagens_whatsapp')
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES)
    mensagem = models.TextField('Mensagem')
    ativa = models.BooleanField('Ativa', default=True)

    class Meta:
        verbose_name = 'Mensagem WhatsApp'
        verbose_name_plural = 'Mensagens WhatsApp'
        unique_together = ['loja', 'status']

    def __str__(self):
        return f'{self.loja.nome} - {self.get_status_display()}'

    @classmethod
    def criar_padrao_para_loja(cls, loja):
        for status, mensagem in cls.MENSAGENS_PADRAO.items():
            cls.objects.get_or_create(
                loja=loja,
                status=status,
                defaults={'mensagem': mensagem},
            )

"""Serviço de criação de loja via cadastro público."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from cardapio.models import Categoria
from lojas.models import Loja, MensagemWhatsApp, PerfilUsuario
from lojas.planos import PLANO_GRATIS, TRIAL_DIAS


CATEGORIAS_PADRAO = [
    ('Lanches', 1),
    ('Pratos', 2),
    ('Bebidas', 3),
    ('Sobremesas', 4),
]


def slug_disponivel(slug, excluir_pk=None):
    qs = Loja.objects.filter(slug=slug)
    if excluir_pk:
        qs = qs.exclude(pk=excluir_pk)
    return not qs.exists()


def gerar_slug_unico(nome):
    base = slugify(nome) or 'minha-loja'
    slug = base
    counter = 1
    while not slug_disponivel(slug):
        slug = f'{base}-{counter}'
        counter += 1
    return slug


@transaction.atomic
def criar_loja_completa(dados):
    """
    Cria usuário, loja, perfil, mensagens WhatsApp e categorias padrão.
    dados: dict com todos os campos do cadastro.
    """
    email = dados['email'].strip().lower()
    username = email

    if User.objects.filter(username=username).exists():
        raise ValueError('Este e-mail já está cadastrado.')

    slug = dados.get('slug') or gerar_slug_unico(dados['nome_loja'])
    if not slug_disponivel(slug):
        raise ValueError('Este link do cardápio já está em uso.')

    user = User.objects.create_user(
        username=username,
        email=email,
        password=dados['senha'],
        first_name=dados['nome_responsavel'],
    )

    agora = timezone.now()
    loja = Loja.objects.create(
        nome=dados['nome_loja'],
        slug=slug,
        tipo_negocio=dados.get('tipo_negocio', 'restaurante'),
        descricao=dados.get('descricao', ''),
        email=email,
        telefone=dados.get('telefone_loja', dados.get('telefone', '')),
        whatsapp=dados.get('whatsapp', ''),
        instagram=dados.get('instagram', ''),
        cep=dados.get('cep', ''),
        endereco=dados.get('endereco', ''),
        numero_endereco=dados.get('numero_endereco', ''),
        complemento_endereco=dados.get('complemento_endereco', ''),
        bairro=dados.get('bairro', ''),
        cidade=dados.get('cidade', ''),
        estado=dados.get('estado', ''),
        horario_funcionamento=dados.get('horario_funcionamento', 'Seg a Dom: 18h às 23h'),
        tempo_entrega_estimado=dados.get('tempo_entrega_estimado', '30 a 50 min'),
        taxa_entrega=Decimal(str(dados.get('taxa_entrega', 0))),
        pedido_minimo=Decimal(str(dados.get('pedido_minimo', 0))),
        aceita_entrega=bool(dados.get('aceita_entrega', True)),
        aceita_retirada=bool(dados.get('aceita_retirada', True)),
        cor_primaria=dados.get('cor_primaria', '#FF6B35'),
        cor_secundaria=dados.get('cor_secundaria', '#1A1A2E'),
        plano=PLANO_GRATIS,
        plano_expira_em=agora + timedelta(days=TRIAL_DIAS),
        plano_atualizado_em=agora,
    )

    if dados.get('logo'):
        loja.logo = dados['logo']
    if dados.get('banner'):
        loja.banner = dados['banner']
    loja.save()

    perfil, _ = PerfilUsuario.objects.get_or_create(user=user)
    perfil.loja = loja
    perfil.is_super_admin = False
    perfil.save()

    MensagemWhatsApp.criar_padrao_para_loja(loja)

    for nome_cat, ordem in CATEGORIAS_PADRAO:
        Categoria.objects.get_or_create(loja=loja, nome=nome_cat, defaults={'ordem': ordem})

    return user, loja

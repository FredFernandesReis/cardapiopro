from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.mixins import LojaRequiredMixin, SuperAdminRequiredMixin
from core.qrcode_utils import gerar_qrcode
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from lojas.forms import (
    LojaForm, UsuarioLojaForm, ConfiguracoesForm, MensagemWhatsAppForm,
    CadastroEtapa1Form, CadastroEtapa2Form, CadastroEtapa3Form,
    CadastroEtapa4Form, CadastroEtapa5Form,
)
from lojas.models import Loja, PerfilUsuario, MensagemWhatsApp
from lojas.planos import (
    PLANO_PRO_PRECO,
    PLANO_PRO_PRECO_ORIGINAL,
    TRIAL_DIAS,
    WHATSAPP_SUPORTE_FORMATADO,
    mensagem_upgrade_pro,
    whatsapp_suporte_url,
)
from lojas.services import criar_loja_completa, gerar_slug_unico, slug_disponivel


CADASTRO_SESSION_KEY = 'cadastro_loja'
CADASTRO_ETAPAS = [
    {'num': 1, 'titulo': 'Sua conta', 'icone': 'bi-person'},
    {'num': 2, 'titulo': 'Seu negócio', 'icone': 'bi-shop'},
    {'num': 3, 'titulo': 'Endereço', 'icone': 'bi-geo-alt'},
    {'num': 4, 'titulo': 'Entrega', 'icone': 'bi-truck'},
    {'num': 5, 'titulo': 'Aparência', 'icone': 'bi-palette'},
]

FORMS_ETAPAS = {
    1: CadastroEtapa1Form,
    2: CadastroEtapa2Form,
    3: CadastroEtapa3Form,
    4: CadastroEtapa4Form,
    5: CadastroEtapa5Form,
}


def _get_cadastro_data(request):
    return request.session.get(CADASTRO_SESSION_KEY, {})


def _save_cadastro_data(request, data):
    atual = _get_cadastro_data(request)
    atual.update(data)
    request.session[CADASTRO_SESSION_KEY] = atual
    request.session.modified = True


def criar_loja_landing(request):
    """Página inicial de cadastro."""
    if request.user.is_authenticated:
        perfil = getattr(request.user, 'perfil', None)
        if perfil and perfil.loja:
            return redirect('dashboard')
    return render(request, 'lojas/cadastro/landing.html', {
        'preco_pro': PLANO_PRO_PRECO,
        'preco_pro_original': PLANO_PRO_PRECO_ORIGINAL,
        'trial_dias': TRIAL_DIAS,
        'whatsapp_suporte': WHATSAPP_SUPORTE_FORMATADO,
        'whatsapp_upgrade_url': whatsapp_suporte_url(),
    })


def criar_loja_etapa(request, etapa):
    """Wizard de cadastro multi-etapas."""
    if request.user.is_authenticated:
        perfil = getattr(request.user, 'perfil', None)
        if perfil and perfil.loja:
            return redirect('dashboard')

    etapa = int(etapa)
    if etapa < 1 or etapa > 5:
        return redirect('criar_loja_etapa', etapa=1)

    # Verifica se etapas anteriores foram preenchidas
    dados = _get_cadastro_data(request)
    for e in range(1, etapa):
        if f'etapa_{e}' not in dados:
            return redirect('criar_loja_etapa', etapa=e)

    form_class = FORMS_ETAPAS[etapa]

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES if etapa == 5 else None)
        if form.is_valid():
            etapa_data = form.cleaned_data.copy()
            # Remove campos que não são serializáveis na sessão
            files_data = {}
            if etapa == 5:
                if etapa_data.get('logo'):
                    files_data['logo'] = etapa_data.pop('logo')
                if etapa_data.get('banner'):
                    files_data['banner'] = etapa_data.pop('banner')

            # Converte Decimals para string para sessão
            for key, val in etapa_data.items():
                if hasattr(val, 'quantize'):
                    etapa_data[key] = str(val)

            dados[f'etapa_{etapa}'] = etapa_data
            request.session[CADASTRO_SESSION_KEY] = dados
            request.session.modified = True

            if etapa < 5:
                return redirect('criar_loja_etapa', etapa=etapa + 1)

            # Etapa final: criar loja
            try:
                todos_dados = {}
                for e in range(1, 6):
                    todos_dados.update(dados.get(f'etapa_{e}', {}))
                todos_dados.update(files_data)

                user, loja = criar_loja_completa(todos_dados)
                del request.session[CADASTRO_SESSION_KEY]
                login(request, user)
                messages.success(
                    request,
                    f'Parabéns! Sua loja {loja.nome} foi criada com sucesso!',
                )
                return redirect('cadastro_sucesso')
            except ValueError as e:
                messages.error(request, str(e))
                return redirect('criar_loja_etapa', etapa=1)
    else:
        initial = dados.get(f'etapa_{etapa}', {})
        form = form_class(initial=initial)

    return render(request, 'lojas/cadastro/etapa.html', {
        'form': form,
        'etapa': etapa,
        'etapa_anterior': etapa - 1,
        'etapas': CADASTRO_ETAPAS,
        'dados': dados,
        'total_etapas': 5,
    })


def cadastro_sucesso(request):
    """Página de sucesso após criar loja."""
    if not request.user.is_authenticated:
        return redirect('login')
    perfil = getattr(request.user, 'perfil', None)
    loja = perfil.loja if perfil else None
    if not loja:
        return redirect('dashboard')
    return render(request, 'lojas/cadastro/sucesso.html', {
        'loja': loja,
        'trial_dias': TRIAL_DIAS,
    })


def verificar_slug(request):
    """API para verificar disponibilidade do slug."""
    slug = request.GET.get('slug', '')
    from django.utils.text import slugify
    slug = slugify(slug)
    disponivel = slug_disponivel(slug) if slug else False
    sugestao = gerar_slug_unico(slug) if slug and not disponivel else slug
    return JsonResponse({'disponivel': disponivel, 'slug': slug, 'sugestao': sugestao})


# --- Super Admin ---

class SuperAdminLojaListView(SuperAdminRequiredMixin, ListView):
    model = Loja
    template_name = 'lojas/superadmin/lista.html'
    context_object_name = 'lojas'


class SuperAdminLojaCreateView(SuperAdminRequiredMixin, CreateView):
    model = Loja
    form_class = LojaForm
    template_name = 'lojas/superadmin/form.html'
    success_url = reverse_lazy('superadmin_lojas')

    def form_valid(self, form):
        messages.success(self.request, 'Loja criada com sucesso!')
        return super().form_valid(form)


class SuperAdminLojaUpdateView(SuperAdminRequiredMixin, UpdateView):
    model = Loja
    form_class = LojaForm
    template_name = 'lojas/superadmin/form.html'
    success_url = reverse_lazy('superadmin_lojas')

    def form_valid(self, form):
        form.instance.plano_atualizado_em = timezone.now()
        messages.success(self.request, 'Loja atualizada com sucesso!')
        return super().form_valid(form)


@require_POST
def superadmin_ativar_pro(request, loja_id):
    """Super admin ativa plano Pro manualmente após pagamento."""
    if not request.user.is_authenticated:
        return redirect('login')
    perfil = getattr(request.user, 'perfil', None)
    if not perfil or not perfil.is_super_admin:
        return redirect('login')

    loja = get_object_or_404(Loja, pk=loja_id)
    loja.ativar_plano_pro()
    messages.success(request, f'Plano Pro ativado para {loja.nome} por 30 dias!')
    return redirect('superadmin_lojas')


def plano_view(request):
    """Página de planos para o lojista."""
    if not request.user.is_authenticated:
        return redirect('login')

    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        loja = get_object_or_404(Loja, pk=loja_id) if loja_id else None
    elif perfil and perfil.loja:
        loja = perfil.loja
    else:
        return redirect('login')

    if not loja:
        return redirect('superadmin_lojas')

    return render(request, 'lojas/plano.html', {
        'loja': loja,
        'preco_pro': PLANO_PRO_PRECO,
        'preco_pro_original': PLANO_PRO_PRECO_ORIGINAL,
        'trial_dias': TRIAL_DIAS,
        'whatsapp_suporte': WHATSAPP_SUPORTE_FORMATADO,
        'whatsapp_upgrade_url': whatsapp_suporte_url(mensagem_upgrade_pro(loja.nome)),
    })


def superadmin_criar_usuario(request, loja_id):
    """Super admin cria usuário para uma loja."""
    if not request.user.is_authenticated:
        return redirect('login')
    perfil = getattr(request.user, 'perfil', None)
    if not perfil or not perfil.is_super_admin:
        return redirect('login')

    loja = get_object_or_404(Loja, pk=loja_id)

    if request.method == 'POST':
        form = UsuarioLojaForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
                email=form.cleaned_data.get('email', ''),
                first_name=form.cleaned_data.get('first_name', ''),
            )
            PerfilUsuario.objects.create(user=user, loja=loja)
            messages.success(request, f'Usuário {user.username} criado com sucesso!')
            return redirect('superadmin_lojas')
    else:
        form = UsuarioLojaForm()

    return render(request, 'lojas/superadmin/criar_usuario.html', {'form': form, 'loja': loja})


def superadmin_selecionar_loja(request, loja_id):
    """Super admin seleciona loja para gerenciar."""
    if not request.user.is_authenticated:
        return redirect('login')
    perfil = getattr(request.user, 'perfil', None)
    if not perfil or not perfil.is_super_admin:
        return redirect('login')

    loja = get_object_or_404(Loja, pk=loja_id, ativa=True)
    request.session['loja_ativa_id'] = loja.id
    messages.success(request, f'Gerenciando: {loja.nome}')
    return redirect('dashboard')


# --- Configurações da Loja ---

class ConfiguracoesView(LojaRequiredMixin, UpdateView):
    model = Loja
    form_class = ConfiguracoesForm
    template_name = 'lojas/configuracoes.html'

    def get_object(self):
        return self.get_loja()

    def get_success_url(self):
        return reverse_lazy('configuracoes')

    def form_valid(self, form):
        messages.success(self.request, 'Configurações salvas com sucesso!')
        return super().form_valid(form)


def mensagens_whatsapp_view(request):
    """Editar mensagens automáticas do WhatsApp."""
    mixin = LojaRequiredMixin()
    mixin.request = request
    if not request.user.is_authenticated:
        return redirect('login')

    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        if not loja_id:
            return redirect('superadmin_lojas')
        loja = get_object_or_404(Loja, pk=loja_id)
    elif perfil and perfil.loja:
        loja = perfil.loja
    else:
        return redirect('login')

    mensagens = MensagemWhatsApp.objects.filter(loja=loja)

    if request.method == 'POST':
        for msg in mensagens:
            campo = f'mensagem_{msg.status}'
            if campo in request.POST:
                msg.mensagem = request.POST[campo]
                ativa_campo = f'ativa_{msg.status}'
                msg.ativa = ativa_campo in request.POST
                msg.save()
        messages.success(request, 'Mensagens atualizadas!')
        return redirect('mensagens_whatsapp')

    return render(request, 'lojas/mensagens_whatsapp.html', {
        'loja': loja,
        'mensagens': mensagens,
    })


def qrcode_view(request):
    """Exibir e baixar QR Code da loja."""
    if not request.user.is_authenticated:
        return redirect('login')

    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        loja = get_object_or_404(Loja, pk=loja_id) if loja_id else None
    elif perfil and perfil.loja:
        loja = perfil.loja
    else:
        return redirect('login')

    if not loja:
        return redirect('superadmin_lojas')

    import base64
    buffer, url = gerar_qrcode(loja, request)
    qrcode_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return render(request, 'lojas/qrcode.html', {
        'loja': loja,
        'url_cardapio': url,
        'qrcode_base64': qrcode_base64,
    })


def qrcode_download(request):
    """Download do QR Code em PNG."""
    if not request.user.is_authenticated:
        return redirect('login')

    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        loja = get_object_or_404(Loja, pk=loja_id) if loja_id else None
    elif perfil and perfil.loja:
        loja = perfil.loja
    else:
        return redirect('login')

    buffer, _ = gerar_qrcode(loja, request)
    response = HttpResponse(buffer.getvalue(), content_type='image/png')
    response['Content-Disposition'] = f'attachment; filename="qrcode-{loja.slug}.png"'
    return response


@require_POST
def toggle_status_loja(request):
    """Alternar status aberto/fechado da loja."""
    if not request.user.is_authenticated:
        return redirect('login')

    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        loja = get_object_or_404(Loja, pk=loja_id) if loja_id else None
    elif perfil and perfil.loja:
        loja = perfil.loja
    else:
        return redirect('login')

    if loja:
        loja.status = Loja.STATUS_FECHADO if loja.status == Loja.STATUS_ABERTO else Loja.STATUS_ABERTO
        loja.save()
        status_text = 'aberta' if loja.status == Loja.STATUS_ABERTO else 'fechada'
        messages.success(request, f'Loja {status_text}!')

    return redirect('dashboard')

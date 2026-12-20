from django import forms
from django.contrib.auth.models import User
from django.utils.text import slugify

from lojas.models import Loja, MensagemWhatsApp
from lojas.services import slug_disponivel


class LojaForm(forms.ModelForm):
    class Meta:
        model = Loja
        fields = [
            'nome', 'slug', 'logo', 'banner', 'telefone', 'whatsapp',
            'endereco', 'horario_funcionamento', 'taxa_entrega',
            'pedido_minimo', 'status', 'cor_primaria', 'cor_secundaria', 'ativa',
            'plano', 'plano_expira_em',
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'telefone': forms.TextInput(attrs={'class': 'form-control'}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control'}),
            'endereco': forms.TextInput(attrs={'class': 'form-control'}),
            'horario_funcionamento': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'taxa_entrega': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'pedido_minimo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'cor_primaria': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'cor_secundaria': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'ativa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'plano': forms.Select(attrs={'class': 'form-select'}),
            'plano_expira_em': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }


class ConfiguracoesForm(forms.ModelForm):
    class Meta:
        model = Loja
        fields = [
            'nome', 'tipo_negocio', 'descricao', 'email', 'logo', 'banner',
            'telefone', 'whatsapp', 'instagram',
            'cep', 'endereco', 'numero_endereco', 'complemento_endereco',
            'bairro', 'cidade', 'estado',
            'horario_funcionamento', 'tempo_entrega_estimado',
            'taxa_entrega', 'pedido_minimo',
            'aceita_entrega', 'aceita_retirada',
            'cor_primaria', 'cor_secundaria',
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_negocio': forms.Select(attrs={'class': 'form-select'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'logo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'banner': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'telefone': forms.TextInput(attrs={'class': 'form-control'}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control'}),
            'instagram': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@sua_loja'}),
            'cep': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '00000-000'}),
            'endereco': forms.TextInput(attrs={'class': 'form-control'}),
            'numero_endereco': forms.TextInput(attrs={'class': 'form-control'}),
            'complemento_endereco': forms.TextInput(attrs={'class': 'form-control'}),
            'bairro': forms.TextInput(attrs={'class': 'form-control'}),
            'cidade': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 2, 'placeholder': 'SP'}),
            'horario_funcionamento': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'tempo_entrega_estimado': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '30 a 50 min'}),
            'taxa_entrega': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'pedido_minimo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'aceita_entrega': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'aceita_retirada': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'cor_primaria': forms.TextInput(attrs={'class': 'form-control form-control-color'}),
            'cor_secundaria': forms.TextInput(attrs={'class': 'form-control form-control-color'}),
        }


class UsuarioLojaForm(forms.Form):
    username = forms.CharField(label='Usuário', widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label='Senha', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(label='E-mail', required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(label='Nome', required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))


class MensagemWhatsAppForm(forms.ModelForm):
    class Meta:
        model = MensagemWhatsApp
        fields = ['mensagem', 'ativa']
        widgets = {
            'mensagem': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ativa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# --- Cadastro público (multi-etapas) ---

class CadastroEtapa1Form(forms.Form):
    """Dados do responsável."""
    nome_responsavel = forms.CharField(
        label='Seu nome completo',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'João Silva'}),
    )
    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'seu@email.com'}),
    )
    telefone = forms.CharField(
        label='Seu WhatsApp',
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': '(11) 99999-9999'}),
    )
    senha = forms.CharField(
        label='Senha',
        min_length=6,
        widget=forms.PasswordInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Mínimo 6 caracteres'}),
    )
    confirmar_senha = forms.CharField(
        label='Confirmar senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control form-control-lg'}),
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('Este e-mail já está cadastrado. Faça login.')
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('senha') != cleaned.get('confirmar_senha'):
            raise forms.ValidationError('As senhas não coincidem.')
        return cleaned


class CadastroEtapa2Form(forms.Form):
    """Dados do negócio."""
    nome_loja = forms.CharField(
        label='Nome da loja',
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Burger House'}),
    )
    tipo_negocio = forms.ChoiceField(
        label='Tipo de negócio',
        choices=Loja.TIPO_NEGOCIO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'}),
    )
    slug = forms.SlugField(
        label='Link do seu cardápio',
        max_length=200,
        help_text='Será o endereço do seu cardápio online',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'burger-house'}),
    )
    descricao = forms.CharField(
        label='Descrição da loja',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 3,
            'placeholder': 'Conte um pouco sobre seu negócio...',
        }),
    )

    def clean_slug(self):
        slug = slugify(self.cleaned_data['slug'])
        if not slug:
            raise forms.ValidationError('Informe um link válido.')
        if not slug_disponivel(slug):
            raise forms.ValidationError('Este link já está em uso. Escolha outro.')
        return slug

    def clean_nome_loja(self):
        return self.cleaned_data['nome_loja'].strip()


class CadastroEtapa3Form(forms.Form):
    """Endereço e contato."""
    cep = forms.CharField(label='CEP', max_length=10, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '00000-000', 'id': 'id_cep'}))
    endereco = forms.CharField(label='Rua / Avenida', max_length=300, widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_endereco'}))
    numero_endereco = forms.CharField(label='Número', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))
    complemento_endereco = forms.CharField(label='Complemento', required=False, max_length=200, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sala, loja...'}))
    bairro = forms.CharField(label='Bairro', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_bairro'}))
    cidade = forms.CharField(label='Cidade', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_cidade'}))
    estado = forms.CharField(label='Estado (UF)', max_length=2, widget=forms.TextInput(attrs={'class': 'form-control', 'maxlength': 2, 'placeholder': 'SP', 'id': 'id_estado'}))
    telefone_loja = forms.CharField(label='Telefone da loja', max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(11) 3333-3333'}))
    whatsapp = forms.CharField(label='WhatsApp para pedidos', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(11) 99999-9999'}))
    instagram = forms.CharField(label='Instagram', required=False, max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@sua_loja'}))


class CadastroEtapa4Form(forms.Form):
    """Operação e entrega."""
    horario_funcionamento = forms.CharField(
        label='Horário de funcionamento',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Seg a Sex: 11h às 23h\nSáb e Dom: 11h às 00h'}),
        initial='Seg a Dom: 11h às 23h',
    )
    tempo_entrega_estimado = forms.CharField(
        label='Tempo de entrega estimado',
        max_length=50,
        initial='30 a 50 min',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '30 a 50 min'}),
    )
    taxa_entrega = forms.DecimalField(
        label='Taxa de entrega (R$)',
        min_value=0, decimal_places=2, initial=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
    )
    pedido_minimo = forms.DecimalField(
        label='Pedido mínimo (R$)',
        min_value=0, decimal_places=2, initial=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
    )
    aceita_entrega = forms.BooleanField(label='Aceita entrega', required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    aceita_retirada = forms.BooleanField(label='Aceita retirada no local', required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))


class CadastroEtapa5Form(forms.Form):
    """Aparência (opcional)."""
    logo = forms.ImageField(label='Logo da loja', required=False, widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}))
    banner = forms.ImageField(label='Banner do cardápio', required=False, widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}))
    cor_primaria = forms.CharField(label='Cor principal', initial='#FF6B35', widget=forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}))
    cor_secundaria = forms.CharField(label='Cor secundária', initial='#1A1A2E', widget=forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}))

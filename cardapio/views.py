from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from cardapio.forms import CategoriaForm, ProdutoForm, AdicionalForm
from cardapio.models import Categoria, Produto, Adicional
from core.mixins import LojaRequiredMixin


def _get_loja(request):
    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        if loja_id:
            from lojas.models import Loja
            return Loja.objects.get(pk=loja_id)
    elif perfil and perfil.loja:
        return perfil.loja
    return None


# --- Categorias ---

def categorias_list(request):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    if not loja:
        return redirect('superadmin_lojas')
    categorias = Categoria.objects.filter(loja=loja)
    return render(request, 'cardapio/categorias/lista.html', {'categorias': categorias, 'loja': loja})


def categoria_criar(request):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    if not loja:
        return redirect('superadmin_lojas')

    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.loja = loja
            cat.save()
            messages.success(request, 'Categoria criada!')
            return redirect('categorias_list')
    else:
        form = CategoriaForm()
    return render(request, 'cardapio/categorias/form.html', {'form': form, 'loja': loja})


def categoria_editar(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    categoria = get_object_or_404(Categoria, pk=pk, loja=loja)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria atualizada!')
            return redirect('categorias_list')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'cardapio/categorias/form.html', {'form': form, 'loja': loja, 'categoria': categoria})


def categoria_excluir(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    categoria = get_object_or_404(Categoria, pk=pk, loja=loja)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoria excluída!')
    return redirect('categorias_list')


# --- Produtos ---

def produtos_list(request):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    if not loja:
        return redirect('superadmin_lojas')
    produtos = Produto.objects.filter(loja=loja).select_related('categoria')
    return render(request, 'cardapio/produtos/lista.html', {'produtos': produtos, 'loja': loja})


def produto_criar(request):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    if not loja:
        return redirect('superadmin_lojas')

    if request.method == 'POST':
        form = ProdutoForm(request.POST, request.FILES)
        if form.is_valid():
            prod = form.save(commit=False)
            prod.loja = loja
            prod.save()
            messages.success(request, 'Produto criado!')
            return redirect('produtos_list')
    else:
        form = ProdutoForm()
        form.fields['categoria'].queryset = Categoria.objects.filter(loja=loja, ativa=True)
    return render(request, 'cardapio/produtos/form.html', {'form': form, 'loja': loja})


def produto_editar(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    produto = get_object_or_404(Produto, pk=pk, loja=loja)

    if request.method == 'POST':
        form = ProdutoForm(request.POST, request.FILES, instance=produto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produto atualizado!')
            return redirect('produtos_list')
    else:
        form = ProdutoForm(instance=produto)
        form.fields['categoria'].queryset = Categoria.objects.filter(loja=loja, ativa=True)
    return render(request, 'cardapio/produtos/form.html', {'form': form, 'loja': loja, 'produto': produto})


def produto_excluir(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    produto = get_object_or_404(Produto, pk=pk, loja=loja)
    if request.method == 'POST':
        produto.delete()
        messages.success(request, 'Produto excluído!')
    return redirect('produtos_list')


# --- Adicionais ---

def adicionais_list(request, produto_id):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    produto = get_object_or_404(Produto, pk=produto_id, loja=loja)
    adicionais = produto.adicionais.all()
    return render(request, 'cardapio/adicionais/lista.html', {
        'produto': produto, 'adicionais': adicionais, 'loja': loja,
    })


def adicional_criar(request, produto_id):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    produto = get_object_or_404(Produto, pk=produto_id, loja=loja)

    if request.method == 'POST':
        form = AdicionalForm(request.POST)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.produto = produto
            ad.save()
            messages.success(request, 'Adicional criado!')
            return redirect('adicionais_list', produto_id=produto.id)
    else:
        form = AdicionalForm()
    return render(request, 'cardapio/adicionais/form.html', {'form': form, 'produto': produto, 'loja': loja})


def adicional_editar(request, produto_id, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    produto = get_object_or_404(Produto, pk=produto_id, loja=loja)
    adicional = get_object_or_404(Adicional, pk=pk, produto=produto)

    if request.method == 'POST':
        form = AdicionalForm(request.POST, instance=adicional)
        if form.is_valid():
            form.save()
            messages.success(request, 'Adicional atualizado!')
            return redirect('adicionais_list', produto_id=produto.id)
    else:
        form = AdicionalForm(instance=adicional)
    return render(request, 'cardapio/adicionais/form.html', {
        'form': form, 'produto': produto, 'loja': loja, 'adicional': adicional,
    })


def adicional_excluir(request, produto_id, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    produto = get_object_or_404(Produto, pk=produto_id, loja=loja)
    adicional = get_object_or_404(Adicional, pk=pk, produto=produto)
    if request.method == 'POST':
        adicional.delete()
        messages.success(request, 'Adicional excluído!')
    return redirect('adicionais_list', produto_id=produto.id)

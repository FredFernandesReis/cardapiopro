from django.shortcuts import redirect, render

from clientes.models import Cliente
from lojas.models import Loja


def _get_loja(request):
    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        if loja_id:
            return Loja.objects.get(pk=loja_id)
    elif perfil and perfil.loja:
        return perfil.loja
    return None


def clientes_list(request):
    if not request.user.is_authenticated:
        return redirect('login')
    loja = _get_loja(request)
    if not loja:
        return redirect('superadmin_lojas')

    clientes = Cliente.objects.filter(loja=loja)
    busca = request.GET.get('q', '').strip()
    if busca:
        clientes = clientes.filter(nome__icontains=busca) | clientes.filter(telefone__icontains=busca)

    return render(request, 'clientes/lista.html', {'clientes': clientes, 'loja': loja, 'busca': busca})

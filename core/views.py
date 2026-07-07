from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from core.utils import get_dashboard_stats


def login_view(request):
    """Login - e-mail e senha."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        return render(request, 'core/login.html', {'error': 'Usuário ou senha inválidos.'})

    return render(request, 'core/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    """Dashboard principal com estatísticas."""
    perfil = getattr(request.user, 'perfil', None)

    if perfil and perfil.is_super_admin:
        loja_id = request.session.get('loja_ativa_id')
        if not loja_id:
            return redirect('superadmin_lojas')
        from lojas.models import Loja
        loja = Loja.objects.get(pk=loja_id)
    elif perfil and perfil.loja:
        loja = perfil.loja
    else:
        return redirect('login')

    request.loja = loja
    stats = get_dashboard_stats(loja)

    return render(request, 'core/dashboard.html', {
        'loja': loja,
        'stats': stats,
    })

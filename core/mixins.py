from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404

from lojas.models import Loja


class LojaRequiredMixin(LoginRequiredMixin):
    """Garante que o usuário está autenticado e vinculado a uma loja."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        perfil = getattr(request.user, 'perfil', None)
        if not perfil:
            raise PermissionDenied('Perfil não encontrado.')

        if perfil.is_super_admin:
            loja_id = request.session.get('loja_ativa_id')
            if loja_id:
                request.loja = get_object_or_404(Loja, pk=loja_id, ativa=True)
            else:
                request.loja = None
        elif perfil.loja:
            request.loja = perfil.loja
        else:
            raise PermissionDenied('Usuário sem loja vinculada.')

        return super().dispatch(request, *args, **kwargs)

    def get_loja(self):
        return getattr(self.request, 'loja', None)


class SuperAdminRequiredMixin(LoginRequiredMixin):
    """Apenas super administradores."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        perfil = getattr(request.user, 'perfil', None)
        if not perfil or not perfil.is_super_admin:
            raise PermissionDenied('Acesso restrito ao super administrador.')
        return super().dispatch(request, *args, **kwargs)

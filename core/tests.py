from django.test import TestCase
from django.core.management import call_command
from django.contrib.auth.models import User
from django.urls import reverse

from lojas.models import Loja, PerfilUsuario


class SetupDemoCommandTests(TestCase):
    def test_creates_demo_users_and_reuses_signal_created_profiles(self):
        call_command('setup_demo', verbosity=0)

        admin = User.objects.get(username='admin')
        demo = User.objects.get(username='demo')
        loja = Loja.objects.get(slug='demo')

        self.assertTrue(admin.perfil.is_super_admin)
        self.assertEqual(demo.perfil.loja, loja)
        self.assertTrue(loja.assinatura_ativa)
        self.assertEqual(PerfilUsuario.objects.count(), 2)

    def test_promotes_an_existing_admin_profile(self):
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@cardapiopro.com',
            password='admin123',
        )

        call_command('setup_demo', verbosity=0)

        admin.perfil.refresh_from_db()
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.perfil.is_super_admin)


class SuperAdminNavigationTests(TestCase):
    def test_store_navigation_is_hidden_until_a_store_is_selected(self):
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@cardapiopro.com',
            password='admin123',
        )
        admin.perfil.is_super_admin = True
        admin.perfil.save(update_fields=['is_super_admin'])
        self.client.force_login(admin)

        response = self.client.get(reverse('superadmin_lojas'))

        self.assertContains(response, 'Gerenciar Lojas')
        self.assertNotContains(response, f'href="{reverse("produtos_list")}"')
        self.assertNotContains(response, f'href="{reverse("clientes_list")}"')
        self.assertNotContains(response, f'href="{reverse("mensagens_whatsapp")}"')

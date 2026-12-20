from decimal import Decimal
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit
from unittest.mock import Mock

from django.test import SimpleTestCase, TestCase
from django.core.management import call_command
from django.contrib.auth.models import User
from django.urls import reverse

from core.whatsapp import gerar_whatsapp_pedido
from lojas.models import Loja, PerfilUsuario


class WhatsAppPedidoTests(SimpleTestCase):
    def criar_pedido(self, whatsapp):
        adicional = SimpleNamespace(nome='Queijo extra', valor=Decimal('2.50'))
        item = SimpleNamespace(
            quantidade=2,
            nome_produto='X-Burger',
            subtotal=Decimal('25.00'),
            observacao='Sem cebola',
            adicionais=SimpleNamespace(all=Mock(return_value=[adicional])),
        )
        pedido = SimpleNamespace(
            loja=SimpleNamespace(nome='Lanchonete', whatsapp=whatsapp),
            numero=42,
            nome_cliente='Ana',
            telefone_cliente='11999990000',
            endereco_completo='Rua A, 10',
            itens=SimpleNamespace(all=Mock(return_value=[item])),
            subtotal=Decimal('25.00'),
            taxa_entrega=Decimal('3.00'),
            total=Decimal('28.00'),
            get_forma_pagamento_display=lambda: 'PIX',
            troco_para=None,
            observacoes='Tocar a campainha',
        )
        return pedido

    def test_order_link_targets_store_and_contains_order_details(self):
        whatsapp = gerar_whatsapp_pedido(self.criar_pedido('(11) 98888-7777'))

        parsed_url = urlsplit(whatsapp['url'])
        self.assertEqual(parsed_url.netloc, 'wa.me')
        self.assertEqual(parsed_url.path, '/5511988887777')
        mensagem = parse_qs(parsed_url.query)['text'][0]
        self.assertIn('NOVO PEDIDO #42', mensagem)
        self.assertIn('2x X-Burger', mensagem)
        self.assertIn('Queijo extra', mensagem)
        self.assertIn('R$ 28,00', mensagem)
        self.assertIn('Tocar a campainha', mensagem)

    def test_order_link_is_not_created_without_store_whatsapp(self):
        self.assertIsNone(gerar_whatsapp_pedido(self.criar_pedido('')))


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

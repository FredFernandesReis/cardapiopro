from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from lojas.models import Loja, PerfilUsuario, MensagemWhatsApp
from cardapio.models import Categoria, Produto, Adicional


class Command(BaseCommand):
    help = 'Inicializa o sistema com super admin e loja demo'

    def handle(self, *args, **options):
        if not User.objects.filter(username='admin').exists():
            user = User.objects.create_superuser(
                username='admin',
                email='admin@cardapiopro.com',
                password='admin123',
            )
            self.stdout.write(self.style.SUCCESS('Super admin criado: admin / admin123'))
        else:
            user = User.objects.get(username='admin')
            self.stdout.write('Super admin já existe.')

        perfil, _ = PerfilUsuario.objects.get_or_create(user=user)
        if not perfil.is_super_admin:
            perfil.is_super_admin = True
            perfil.save(update_fields=['is_super_admin'])

        loja, created = Loja.objects.get_or_create(
            slug='demo',
            defaults={
                'nome': 'Burger House Demo',
                'telefone': '(11) 99999-9999',
                'whatsapp': '5511999999999',
                'endereco': 'Rua das Flores, 123 - Centro',
                'horario_funcionamento': 'Seg a Dom: 18h às 23h',
                'taxa_entrega': 5.00,
                'pedido_minimo': 20.00,
                'status': 'aberto',
                'cor_primaria': '#FF6B35',
                'cor_secundaria': '#1A1A2E',
            },
        )
        if loja.plano_expira_em is None:
            loja.iniciar_trial_gratis()

        if created:
            MensagemWhatsApp.criar_padrao_para_loja(loja)
            self.stdout.write(self.style.SUCCESS(f'Loja demo criada: /{loja.slug}/'))

            if not User.objects.filter(username='demo').exists():
                demo_user = User.objects.create_user(
                    username='demo',
                    password='demo123',
                    first_name='Gerente Demo',
                )
                perfil, _ = PerfilUsuario.objects.get_or_create(user=demo_user)
                perfil.loja = loja
                perfil.save(update_fields=['loja'])
                self.stdout.write(self.style.SUCCESS('Usuário demo criado: demo / demo123'))

            categorias_data = [
                ('Lanches', 1),
                ('Pizzas', 2),
                ('Bebidas', 3),
                ('Sobremesas', 4),
            ]
            cats = {}
            for nome, ordem in categorias_data:
                cat, _ = Categoria.objects.get_or_create(loja=loja, nome=nome, defaults={'ordem': ordem})
                cats[nome] = cat

            produtos_data = [
                ('X-Burger Especial', 'Hambúrguer artesanal 180g, queijo, alface, tomate', cats['Lanches'], 28.90, 24.90, True),
                ('X-Bacon', 'Hambúrguer com bacon crocante e cheddar', cats['Lanches'], 32.90, None, True),
                ('Pizza Margherita', 'Molho, mussarela, tomate e manjericão', cats['Pizzas'], 45.00, None, False),
                ('Pizza Calabresa', 'Molho, mussarela e calabresa', cats['Pizzas'], 42.00, 38.00, False),
                ('Coca-Cola 2L', 'Refrigerante Coca-Cola 2 litros', cats['Bebidas'], 12.00, None, False),
                ('Suco Natural', 'Suco de laranja natural 500ml', cats['Bebidas'], 8.00, None, False),
                ('Brownie', 'Brownie de chocolate com sorvete', cats['Sobremesas'], 15.00, None, True),
            ]

            for nome, desc, cat, preco, promo, destaque in produtos_data:
                prod, _ = Produto.objects.get_or_create(
                    loja=loja, nome=nome,
                    defaults={
                        'descricao': desc, 'categoria': cat,
                        'preco': preco, 'preco_promocional': promo,
                        'destaque': destaque, 'disponivel': True,
                    },
                )
                if nome == 'X-Burger Especial':
                    Adicional.objects.get_or_create(produto=prod, nome='Bacon', defaults={'valor': 4.00})
                    Adicional.objects.get_or_create(produto=prod, nome='Cheddar', defaults={'valor': 3.00})
                    Adicional.objects.get_or_create(produto=prod, nome='Catupiry', defaults={'valor': 3.50})
                elif nome == 'Pizza Margherita':
                    Adicional.objects.get_or_create(produto=prod, nome='Borda recheada', defaults={'valor': 8.00, 'obrigatorio': False})
                    Adicional.objects.get_or_create(produto=prod, nome='Molho extra', defaults={'valor': 2.00})

            self.stdout.write(self.style.SUCCESS('Produtos demo criados!'))
        else:
            self.stdout.write('Loja demo já existe.')

        self.stdout.write(self.style.SUCCESS('\n=== CardápioPro pronto! ==='))
        self.stdout.write('Painel: http://localhost:8000/login/')
        self.stdout.write('Cardápio: http://localhost:8000/demo/')
        self.stdout.write('Super Admin: admin / admin123')
        self.stdout.write('Loja Demo: demo / demo123')

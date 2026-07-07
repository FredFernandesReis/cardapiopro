# CardápioPro

Sistema SaaS de cardápio online para restaurantes, hamburguerias, pizzarias e delivery.

## Tecnologias

- Python / Django 4.2
- Bootstrap 5
- Django Channels (WebSocket)
- SQLite (dev) / PostgreSQL (prod)
- Whitenoise, Pillow, QRCode

## Instalação

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_demo
python manage.py runserver
```

Para WebSocket em tempo real, use Daphne:

```bash
daphne -b 0.0.0.0 -p 8000 cardapiopro.asgi:application
```

## Acesso

| Perfil | Usuário | Senha |
|--------|---------|-------|
| Super Admin | admin | admin123 |
| Loja Demo | demo | demo123 |

- **Painel:** http://localhost:8000/login/
- **Cardápio demo:** http://localhost:8000/demo/

## Funcionalidades

- Multi-tenant (cada loja isolada)
- Dashboard com estatísticas
- CRUD de categorias, produtos e adicionais
- Cardápio público mobile-first
- Carrinho e checkout
- Painel de pedidos em tempo real (WebSocket + som)
- Mensagens WhatsApp personalizáveis
- QR Code para cardápio
- Gestão de clientes automática
- Configurações da loja

## Produção

Variáveis de ambiente:

```env
DEBUG=False
SECRET_KEY=sua-chave-secreta
ALLOWED_HOSTS=seudominio.com
DATABASE_URL=postgres://user:pass@host/db
REDIS_URL=redis://localhost:6379
SITE_URL=https://seudominio.com
```

## Estrutura

```
cardapiopro/     # Settings e URLs
core/            # Login, dashboard, utilitários
lojas/           # Multi-tenant, configurações
cardapio/        # Categorias, produtos, adicionais
pedidos/         # Pedidos, cardápio público, WebSocket
clientes/        # Base de clientes
templates/       # Templates HTML
static/          # CSS, JS, assets
```

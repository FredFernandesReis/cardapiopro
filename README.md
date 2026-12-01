# CardápioPro

Sistema SaaS de cardápio online para restaurantes, hamburguerias, pizzarias e delivery.

## Tecnologias

- Python / Django 4.2
- Bootstrap 5
- Django Channels (WebSocket)
- SQLite (desenvolvimento) / PostgreSQL (produção)
- Redis, Daphne, WhiteNoise, Pillow e QRCode

## Desenvolvimento local

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_demo
python manage.py runserver
```

O comando `setup_demo` cria usuários com senhas públicas de demonstração.
Use-o apenas em ambiente local; não o execute em produção.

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

## Implantação em VPS com Docker Compose

Requisitos: Docker Engine com o plugin Docker Compose, domínio apontado para a VPS
e um proxy reverso com HTTPS (por exemplo, Nginx ou Caddy). Na pasta do projeto:

1. Crie o arquivo de ambiente e gere valores únicos:

   ```bash
   cp .env.example .env
   openssl rand -hex 48
   openssl rand -hex 32
   ```

2. No `.env`, configure `SECRET_KEY`, `POSTGRES_PASSWORD`, `ALLOWED_HOSTS`,
   `CSRF_TRUSTED_ORIGINS` e `SITE_URL` para o seu domínio. Use uma senha
   hexadecimal longa em `POSTGRES_PASSWORD`, sem caracteres especiais.
3. Inicie os serviços:

   ```bash
   docker compose up -d --build
   ```

   O serviço executa as migrações e coleta os arquivos estáticos ao iniciar.
   O app fica disponível apenas em `127.0.0.1:8000`; configure o proxy reverso
   para encaminhar HTTP e WebSocket, preservando `Host` e enviando
   `X-Forwarded-Proto`.
   O exemplo ativa HSTS por um ano; mantenha esse valor somente depois de
   confirmar que o HTTPS do domínio está funcionando corretamente.
4. Crie o primeiro usuário administrativo:

   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

5. Confira o estado e os logs:

   ```bash
   docker compose ps
   docker compose logs -f web
   ```

Os volumes `postgres_data` e `media_data` persistem banco e uploads entre
atualizações do container. Faça backups desses volumes antes de atualizar ou
migrar a VPS. Não execute `setup_demo` em produção, pois ele cria contas com
senhas públicas. Nunca envie `.env`, bancos locais, backups ou a chave privada
VAPID para o GitHub. As notificações push só serão habilitadas quando
`VAPID_PRIVATE_KEY` for configurada com a chave privada correspondente.

Atualizações futuras:

```bash
git pull
docker compose up -d --build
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

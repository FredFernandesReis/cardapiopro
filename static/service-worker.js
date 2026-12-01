
self.addEventListener('install', (event) => {
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(self.clients.claim());
});

self.addEventListener('push', (event) => {
    let dados = {};

    if (event.data) {
        try {
            dados = event.data.json();
        } catch (erro) {
            dados = {
                title: 'Novo pedido!',
                body: event.data.text()
            };
        }
    }

    const titulo = dados.title || 'Cardápio Pro';
    const opcoes = {
        body: dados.body || 'Você recebeu uma nova notificação.',
        icon: dados.icon || '/media/produtos/logo.PNG',
        badge: dados.badge || '/media/produtos/logo.PNG',
        tag: dados.tag || 'cardapiopro-notificacao',
        data: {
            url: dados.url || '/painel/pedidos/'
        },
        vibrate: [200, 100, 200]
    };

    event.waitUntil(
        self.registration.showNotification(titulo, opcoes)
    );
});

self.addEventListener('notificationclick', (event) => {
    event.notification.close();

    const url = event.notification.data?.url || '/painel/pedidos/';

    event.waitUntil(
        self.clients.matchAll({
            type: 'window',
            includeUncontrolled: true
        }).then((clientes) => {
            for (const cliente of clientes) {
                if ('focus' in cliente) {
                    cliente.navigate(url);
                    return cliente.focus();
                }
            }

            return self.clients.openWindow(url);
        })
    );
});

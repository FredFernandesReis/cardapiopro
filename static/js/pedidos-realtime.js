/**
 * CardápioPro - Pedidos em tempo real + WhatsApp
 */
(function() {
    'use strict';

    const STATUS_LABELS = {
        recebido: '🟡 Pedido recebido',
        aceito: '🔵 Pedido aceito',
        preparo: '🟠 Em preparo',
        entrega: '🛵 Saiu para entrega',
        entregue: '✅ Entregue',
        cancelado: '❌ Cancelado',
    };

    function playNotificationSound() {
        try {
            const audio = document.getElementById('som-novo-pedido');
            if (audio) audio.play().catch(() => playBeep());
            else playBeep();
        } catch (e) { playBeep(); }
    }

    function playBeep() {
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.frequency.value = 880;
            gain.gain.setValueAtTime(0.3, ctx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.5);
            osc.start(ctx.currentTime);
            osc.stop(ctx.currentTime + 0.5);
        } catch (e) {}
    }

    function showNotification(pedido) {
        const container = document.getElementById('notificacao-novo-pedido');
        const toast = document.createElement('div');
        toast.className = 'toast show';
        toast.innerHTML = `
            <div class="toast-header bg-success text-white">
                <i class="bi bi-bell-fill me-2"></i>
                <strong class="me-auto">Novo Pedido #${pedido.numero}</strong>
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">${pedido.nome_cliente} — R$ ${parseFloat(pedido.total).toFixed(2)}</div>
        `;
        container.appendChild(toast);
        playNotificationSound();
        setTimeout(() => toast.remove(), 8000);
    }

    function showWhatsAppModal(whatsapp) {
        if (!whatsapp) return;

        let modal = document.getElementById('whatsapp-modal');
        if (!modal) {
            modal = document.createElement('div');
            modal.id = 'whatsapp-modal';
            modal.className = 'modal fade';
            modal.innerHTML = `
                <div class="modal-dialog modal-dialog-centered">
                    <div class="modal-content">
                        <div class="modal-header bg-success text-white">
                            <h5 class="modal-title"><i class="bi bi-whatsapp"></i> Mensagem para o cliente</h5>
                            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <p class="text-muted small mb-2">Para: <strong id="wa-telefone"></strong></p>
                            <div class="wa-preview p-3 rounded" id="wa-mensagem"></div>
                            <p class="text-muted small mt-3 mb-0" id="wa-modo-info"></p>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Fechar</button>
                            <a href="#" target="_blank" class="btn btn-success" id="wa-enviar-btn">
                                <i class="bi bi-whatsapp"></i> Enviar no WhatsApp
                            </a>
                        </div>
                    </div>
                </div>`;
            document.body.appendChild(modal);
        }

        document.getElementById('wa-telefone').textContent = whatsapp.telefone;
        document.getElementById('wa-mensagem').textContent = whatsapp.mensagem;
        document.getElementById('wa-enviar-btn').href = whatsapp.url;

        const modoInfo = document.getElementById('wa-modo-info');
        if (whatsapp.enviado_automatico) {
            modoInfo.innerHTML = '<i class="bi bi-check-circle text-success"></i> Mensagem enviada automaticamente via API.';
        } else {
            modoInfo.innerHTML = '<i class="bi bi-info-circle"></i> Clique em "Enviar no WhatsApp" — o app abre com a mensagem pronta, é só confirmar o envio.';
        }

        new bootstrap.Modal(modal).show();
    }

    function updateStatusBadge(pedidoId, status) {
        const badge = document.getElementById(`status-${pedidoId}`);
        if (badge) {
            badge.textContent = STATUS_LABELS[status] || status;
            badge.className = `badge status-badge status-${status}`;
        }
        document.querySelectorAll(`.status-btn[data-pedido-id="${pedidoId}"]`).forEach(btn => {
            btn.classList.toggle('active', btn.dataset.status === status);
        });
    }

    async function changeStatus(pedidoId, status) {
        const formData = new FormData();
        formData.append('status', status);
        formData.append('csrfmiddlewaretoken', CSRF_TOKEN);

        const resp = await fetch(`/painel/pedidos/${pedidoId}/status/`, {
            method: 'POST',
            body: formData,
        });

        const data = await resp.json();
        if (data.success) {
            updateStatusBadge(pedidoId, status);
            if (data.whatsapp) {
                showWhatsAppModal(data.whatsapp);
            }
        }
    }

    document.querySelectorAll('.status-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            changeStatus(btn.dataset.pedidoId, btn.dataset.status);
        });
    });

    let pollingAtivo = false;
    function iniciarPolling() {
        if (pollingAtivo) return;
        pollingAtivo = true;
        // Sem WebSocket disponível: atualiza suavemente sem loop agressivo.
        setInterval(() => {
            const modalAberto = document.querySelector('.modal.show');
            if (document.visibilityState === 'visible' && !modalAberto) {
                location.reload();
            }
        }, 30000);
    }

    if (typeof LOJA_ID !== 'undefined') {
        let wsConectado = false;

        function conectarWS() {
            let ws;
            try {
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                ws = new WebSocket(`${protocol}//${window.location.host}/ws/pedidos/${LOJA_ID}/`);
            } catch (e) {
                iniciarPolling();
                return;
            }

            ws.onopen = () => { wsConectado = true; };

            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                if (data.type === 'novo_pedido') {
                    showNotification(data.pedido);
                    setTimeout(() => location.reload(), 1500);
                } else if (data.type === 'status_atualizado') {
                    updateStatusBadge(data.pedido.id, data.pedido.status);
                }
            };

            ws.onclose = () => {
                if (wsConectado) {
                    // Estava conectado e caiu: tenta reconectar.
                    wsConectado = false;
                    setTimeout(conectarWS, 3000);
                } else {
                    // WebSocket indisponível neste servidor: usa polling.
                    iniciarPolling();
                }
            };

            ws.onerror = () => { try { ws.close(); } catch (e) {} };
        }

        conectarWS();
    }
})();

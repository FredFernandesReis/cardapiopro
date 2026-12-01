
(function () {
    'use strict';

    const botao = document.getElementById('btn-notificacoes');
    const status = document.getElementById('status-notificacoes');

    if (!botao) return;

    const config = window.NOTIFICACOES_CONFIG || {};

    function mostrarStatus(mensagem, erro = false) {
        if (!status) return;

        status.textContent = mensagem;
        status.className = erro
            ? 'text-danger small mt-2'
            : 'text-success small mt-2';
    }

    function obterCookie(nome) {
        const cookies = document.cookie.split(';');

        for (const cookie of cookies) {
            const partes = cookie.trim().split('=');

            if (partes[0] === nome) {
                return decodeURIComponent(partes.slice(1).join('='));
            }
        }

        return null;
    }

    function converterChavePublica(chave) {
        const padding = '='.repeat((4 - chave.length % 4) % 4);
        const base64 = (chave + padding)
            .replace(/-/g, '+')
            .replace(/_/g, '/');

        const dados = window.atob(base64);
        const saida = new Uint8Array(dados.length);

        for (let i = 0; i < dados.length; i++) {
            saida[i] = dados.charCodeAt(i);
        }

        return saida;
    }

    async function enviarDados(url, dados) {
        const resposta = await fetch(url, {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': obterCookie('csrftoken')
            },
            body: JSON.stringify(dados)
        });

        const resultado = await resposta.json();

        if (!resposta.ok || !resultado.sucesso) {
            throw new Error(resultado.erro || 'Não foi possível concluir a operação.');
        }

        return resultado;
    }

    async function ativarNotificacoes() {
        if (!('serviceWorker' in navigator) || !('PushManager' in window)) {
            throw new Error('Este navegador não oferece suporte a notificações Push.');
        }

        if (!window.isSecureContext) {
            throw new Error('As notificações exigem HTTPS ou localhost.');
        }

        if (!config.chavePublica) {
            throw new Error('A chave pública VAPID não foi configurada.');
        }

        const permissao = await Notification.requestPermission();

        if (permissao !== 'granted') {
            throw new Error('Você não autorizou as notificações no navegador.');
        }

        const registro = await navigator.serviceWorker.register(
            '/service-worker.js'
        );

        await navigator.serviceWorker.ready;

        let inscricao = await registro.pushManager.getSubscription();

        if (!inscricao) {
            inscricao = await registro.pushManager.subscribe({
                userVisibleOnly: true,
                applicationServerKey: converterChavePublica(config.chavePublica)
            });
        }

        await enviarDados(config.urlInscrever, {
            subscription: inscricao.toJSON()
        });

        mostrarStatus('Notificações ativadas neste dispositivo!');
        botao.textContent = 'Desativar notificações';
        botao.dataset.ativo = 'true';
    }

    async function desativarNotificacoes() {
        const registro = await navigator.serviceWorker.getRegistration('/');

        if (!registro) {
            mostrarStatus('Nenhuma inscrição encontrada.', true);
            return;
        }

        const inscricao = await registro.pushManager.getSubscription();

        if (!inscricao) {
            mostrarStatus('Este dispositivo não possui inscrição ativa.', true);
            botao.textContent = 'Ativar notificações';
            botao.dataset.ativo = 'false';
            return;
        }

        await enviarDados(config.urlCancelar, {
            endpoint: inscricao.endpoint
        });

        await inscricao.unsubscribe();

        mostrarStatus('Notificações desativadas neste dispositivo.');
        botao.textContent = 'Ativar notificações';
        botao.dataset.ativo = 'false';
    }

    async function verificarInscricao() {
        if (!('serviceWorker' in navigator) || !('PushManager' in window)) {
            botao.disabled = true;
            botao.textContent = 'Navegador sem suporte a Push';
            return;
        }

        try {
            const registro = await navigator.serviceWorker.getRegistration('/');

            if (registro) {
                const inscricao = await registro.pushManager.getSubscription();

                if (inscricao) {
                    botao.textContent = 'Desativar notificações';
                    botao.dataset.ativo = 'true';
                    return;
                }
            }

            botao.textContent = 'Ativar notificações';
            botao.dataset.ativo = 'false';
        } catch (erro) {
            console.error('Erro ao verificar inscrição:', erro);
        }
    }

    botao.addEventListener('click', async function () {
        botao.disabled = true;
        mostrarStatus('Configurando notificações...');

        try {
            if (botao.dataset.ativo === 'true') {
                await desativarNotificacoes();
            } else {
                await ativarNotificacoes();
            }
        } catch (erro) {
            console.error(erro);
            mostrarStatus(erro.message || 'Erro ao configurar notificações.', true);
        } finally {
            botao.disabled = false;
        }
    });

    verificarInscricao();
})();

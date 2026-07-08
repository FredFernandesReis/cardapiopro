/**
 * Tour guiado do CardápioPro — passo a passo interativo
 */
(function() {
    'use strict';

    const STORAGE_KEY = 'cardapiopro_guia_concluido';

    function getSteps() {
        const cfg = window.GUIA_CONFIG || {};
        const slug = cfg.lojaSlug || '';
        const cardapioUrl = slug ? `/${slug}/` : '#';
        const isSuperAdmin = !!cfg.isSuperAdmin;

        const steps = [
            {
                icon: 'welcome',
                iconClass: 'bi bi-stars',
                title: 'Bem-vindo ao CardápioPro!',
                text: 'Este tour mostra tudo que o sistema faz. Você pode sair a qualquer momento e voltar quando quiser.',
                items: [
                    'Cardápio digital com link próprio',
                    'Pedidos online pelo celular do cliente',
                    'Painel para gerenciar tudo em tempo real',
                    'Integração com WhatsApp',
                ],
                quiz: 'Entendi como o CardápioPro funciona',
            },
            {
                icon: 'dashboard',
                iconClass: 'bi bi-speedometer2',
                title: 'Dashboard — sua central',
                text: 'Aqui você vê o resumo do dia: pedidos, faturamento e status da loja.',
                items: [
                    'Veja pedidos de hoje e em andamento',
                    'Acompanhe o faturamento do dia',
                    'Botão Aberto/Fechado controla se clientes podem pedir',
                    'Atalho rápido para ver seu cardápio público',
                ],
                link: { url: '/dashboard/', label: 'Ir para o Dashboard' },
                quiz: 'Sei usar o Dashboard',
            },
            {
                icon: 'categorias',
                iconClass: 'bi bi-tags',
                title: 'Categorias — organize o cardápio',
                text: 'Antes dos produtos, crie as categorias: Lanches, Bebidas, Sobremesas...',
                items: [
                    'Crie quantas categorias precisar',
                    'Defina a ordem de exibição',
                    'Ative ou desative categorias',
                ],
                link: { url: '/painel/categorias/', label: 'Gerenciar categorias' },
                quiz: 'Sei criar categorias',
            },
            {
                icon: 'produtos',
                iconClass: 'bi bi-box-seam',
                title: 'Produtos — seu cardápio',
                text: 'Cadastre cada item com foto, preço, descrição e adicionais (bacon, queijo extra...).',
                items: [
                    'Adicione foto, nome, preço e descrição',
                    'Marque produtos em destaque (aparecem no topo)',
                    'Crie adicionais opcionais ou obrigatórios',
                    'Ative/desative disponibilidade rapidamente',
                ],
                link: { url: '/painel/produtos/', label: 'Cadastrar produtos' },
                quiz: 'Sei cadastrar produtos',
            },
            {
                icon: 'cardapio',
                iconClass: 'bi bi-phone',
                title: 'Cardápio público — onde o cliente pede',
                text: 'Seu cardápio fica online 24h. O cliente acessa pelo celular, escolhe itens e finaliza o pedido.',
                items: [
                    'Link exclusivo da sua loja',
                    'Funciona perfeitamente no celular',
                    'Cliente adiciona ao carrinho e faz checkout',
                    'Pedido chega automaticamente no seu painel',
                ],
                link: { url: cardapioUrl, label: 'Ver meu cardápio', external: true },
                quiz: 'Entendi como o cliente faz pedidos',
            },
            {
                icon: 'pedidos',
                iconClass: 'bi bi-receipt',
                title: 'Pedidos — receba em tempo real',
                text: 'Quando um cliente finaliza, o pedido aparece no painel. Você atualiza o status com um clique.',
                items: [
                    'Recebido → Aceito → Em preparo → Entrega → Entregue',
                    'Veja nome, telefone, endereço e itens',
                    'Som de alerta quando chega pedido novo',
                    'Cliente é notificado no WhatsApp a cada status',
                ],
                link: { url: '/painel/pedidos/', label: 'Ver painel de pedidos' },
                quiz: 'Sei gerenciar pedidos',
            },
            {
                icon: 'whatsapp',
                iconClass: 'bi bi-whatsapp',
                title: 'WhatsApp — mensagens automáticas',
                text: 'Personalize as mensagens que o cliente recebe em cada etapa do pedido.',
                items: [
                    'Mensagem quando pedido é recebido',
                    'Aviso quando sair para entrega',
                    'Confirmação de entrega',
                    'Textos personalizáveis por loja',
                ],
                link: { url: '/painel/mensagens-whatsapp/', label: 'Configurar WhatsApp' },
                quiz: 'Sei configurar mensagens WhatsApp',
            },
            {
                icon: 'qrcode',
                iconClass: 'bi bi-qr-code',
                title: 'QR Code — imprima na loja',
                text: 'Gere o QR Code do seu cardápio e cole na porta, balcão ou mesas. Cliente escaneia e pede na hora.',
                items: [
                    'QR Code pronto para imprimir',
                    'Download em PNG',
                    'Aponta direto para seu cardápio online',
                ],
                link: { url: '/painel/qrcode/', label: 'Gerar QR Code' },
                quiz: 'Sei usar o QR Code',
            },
            {
                icon: 'config',
                iconClass: 'bi bi-gear',
                title: 'Configurações — dados da loja',
                text: 'Atualize nome, logo, banner, endereço, horário, taxa de entrega e cores do cardápio.',
                items: [
                    'Logo e banner personalizados',
                    'Endereço e horário de funcionamento',
                    'Taxa de entrega e pedido mínimo',
                    'Cores da marca no cardápio',
                ],
                link: { url: '/painel/configuracoes/', label: 'Abrir configurações' },
                quiz: 'Sei configurar minha loja',
            },
            {
                icon: 'clientes',
                iconClass: 'bi bi-people',
                title: 'Clientes — quem já pediu',
                text: 'Lista automática de clientes que fizeram pedidos, com histórico e total gasto.',
                items: [
                    'Cadastro automático no checkout',
                    'Telefone e endereço salvos',
                    'Quantidade de pedidos e valor total',
                ],
                link: { url: '/painel/clientes/', label: 'Ver clientes' },
                quiz: 'Sei consultar clientes',
            },
            {
                icon: 'plano',
                iconClass: 'bi bi-gem',
                title: 'Meu Plano — assinatura',
                text: 'Você começa com 5 dias grátis. Depois, o Plano Pro mantém seu cardápio sempre online.',
                items: [
                    '5 dias de teste grátis ao criar a loja',
                    'Plano Pro: R$ 79,99/mês (promoção)',
                    'Upgrade via WhatsApp com nosso suporte',
                    'Cardápio fica offline se o plano expirar',
                ],
                link: { url: '/painel/plano/', label: 'Ver meu plano' },
                quiz: 'Entendi como funciona o plano',
            },
        ];

        if (isSuperAdmin) {
            steps.push({
                icon: 'admin',
                iconClass: 'bi bi-building',
                title: 'Super Admin — gerenciar lojas',
                text: 'Como administrador, você pode criar lojas, ativar planos Pro e gerenciar qualquer estabelecimento.',
                items: [
                    'Ver todas as lojas cadastradas',
                    'Ativar Plano Pro manualmente',
                    'Criar usuários para cada loja',
                    'Entrar em qualquer loja para gerenciar',
                ],
                link: { url: '/painel/superadmin/lojas/', label: 'Gerenciar lojas' },
                quiz: 'Sei usar o painel Super Admin',
            });
        }

        steps.push({
            icon: 'fim',
            iconClass: 'bi bi-rocket-takeoff',
            title: 'Pronto para vender!',
            text: 'Agora você conhece tudo. Siga esta ordem para começar:',
            items: [
                '1. Configure sua loja (logo, endereço, horário)',
                '2. Crie categorias e cadastre produtos',
                '3. Compartilhe o link ou QR Code',
                '4. Fique de olho no painel de pedidos',
            ],
            quiz: 'Estou pronto para começar!',
            isFinal: true,
        });

        return steps;
    }

    let currentStep = 0;
    let steps = [];

    const overlay = document.getElementById('guia-overlay');
    const body = document.getElementById('guia-body');
    const progressFill = document.getElementById('guia-progress-fill');
    const progressText = document.getElementById('guia-progress-text');
    const dotsContainer = document.getElementById('guia-dots');
    const btnAnterior = document.getElementById('guia-btn-anterior');
    const btnProximo = document.getElementById('guia-btn-proximo');
    const btnSair = document.getElementById('guia-btn-sair');

    if (!overlay) return;

    function renderStep(index) {
        const step = steps[index];
        if (!step) return;

        currentStep = index;
        const pct = ((index + 1) / steps.length) * 100;
        progressFill.style.width = pct + '%';
        progressText.textContent = `${index + 1} / ${steps.length}`;

        let html = `
            <div class="guia-step">
                <div class="guia-step-icon ${step.icon}">
                    <i class="${step.iconClass}"></i>
                </div>
                <h2 id="guia-titulo">${step.title}</h2>
                <p>${step.text}</p>
                <ul class="guia-checklist">
                    ${step.items.map(item => `<li><i class="bi bi-check-circle-fill"></i><span>${item}</span></li>`).join('')}
                </ul>
        `;

        if (step.link) {
            const target = step.link.external ? ' target="_blank"' : '';
            html += `<a href="${step.link.url}" class="guia-link-btn"${target}><i class="bi bi-box-arrow-up-right"></i> ${step.link.label}</a>`;
        }

        if (step.quiz) {
            html += `
                <div class="guia-quiz-box">
                    <label>
                        <input type="checkbox" id="guia-quiz-check" ${step.isFinal ? '' : ''}>
                        <span>${step.quiz}</span>
                    </label>
                </div>
            `;
        }

        html += '</div>';
        body.innerHTML = html;

        btnAnterior.disabled = index === 0;
        if (step.isFinal) {
            btnProximo.innerHTML = '<i class="bi bi-check-lg"></i> Concluir';
            btnProximo.classList.remove('btn-primary');
            btnProximo.classList.add('btn-success');
        } else {
            btnProximo.innerHTML = 'Próximo <i class="bi bi-arrow-right"></i>';
            btnProximo.classList.remove('btn-success');
            btnProximo.classList.add('btn-primary');
        }

        renderDots();
        body.scrollTop = 0;
    }

    function renderDots() {
        dotsContainer.innerHTML = steps.map((_, i) =>
            `<button type="button" class="guia-dot ${i === currentStep ? 'active' : ''} ${i < currentStep ? 'done' : ''}" data-step="${i}" aria-label="Passo ${i + 1}"></button>`
        ).join('');

        dotsContainer.querySelectorAll('.guia-dot').forEach(dot => {
            dot.addEventListener('click', () => renderStep(parseInt(dot.dataset.step, 10)));
        });
    }

    function abrir(inicio = 0) {
        steps = getSteps();
        currentStep = inicio;
        overlay.hidden = false;
        document.body.style.overflow = 'hidden';
        renderStep(currentStep);
    }

    function fechar(marcarConcluido = false) {
        overlay.hidden = true;
        document.body.style.overflow = '';
        if (marcarConcluido) {
            try { localStorage.setItem(STORAGE_KEY, '1'); } catch (e) {}
        }
    }

    function proximo() {
        const check = document.getElementById('guia-quiz-check');
        if (check && !check.checked && !steps[currentStep].isFinal) {
            check.closest('.guia-quiz-box').style.borderColor = '#f59e0b';
            check.closest('.guia-quiz-box').style.background = '#fffbeb';
            return;
        }

        if (currentStep >= steps.length - 1) {
            fechar(true);
            return;
        }
        renderStep(currentStep + 1);
    }

    function anterior() {
        if (currentStep > 0) renderStep(currentStep - 1);
    }

    btnProximo.addEventListener('click', proximo);
    btnAnterior.addEventListener('click', anterior);
    btnSair.addEventListener('click', () => fechar(false));

    overlay.addEventListener('click', e => {
        if (e.target === overlay) fechar(false);
    });

    document.addEventListener('keydown', e => {
        if (overlay.hidden) return;
        if (e.key === 'Escape') fechar(false);
    });

    document.querySelectorAll('[data-abrir-guia]').forEach(btn => {
        btn.addEventListener('click', e => {
            e.preventDefault();
            abrir(0);
        });
    });

    // Auto-abrir na primeira visita ao dashboard
    if (window.GUIA_CONFIG && window.GUIA_CONFIG.autoAbrir) {
        try {
            if (!localStorage.getItem(STORAGE_KEY)) {
                setTimeout(() => abrir(0), 600);
            }
        } catch (e) {}
    }

    window.GuiaSistema = { abrir, fechar };
})();

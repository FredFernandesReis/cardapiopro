/** Cardápio público */
(function() {
    'use strict';

    const catPills = document.querySelectorAll('.cat-pill[data-cat]');

    if (catPills.length) {
        const observer = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    catPills.forEach(p => p.classList.remove('active'));
                    const id = entry.target.id || 'topo';
                    const pill = document.querySelector(`[data-cat="${id}"]`);
                    if (pill) {
                        pill.classList.add('active');
                        pill.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
                    }
                }
            });
        }, { rootMargin: '-80px 0px -55% 0px', threshold: 0 });

        const topo = document.getElementById('topo');
        if (topo) observer.observe(topo);
        document.querySelectorAll('.menu-block[id]').forEach(s => observer.observe(s));
    }

    catPills.forEach(pill => {
        pill.addEventListener('click', e => {
            e.preventDefault();
            const target = document.querySelector(pill.getAttribute('href'));
            if (target) target.scrollIntoView({ behavior: 'smooth' });
        });
    });

    document.querySelectorAll('.input-tel').forEach(input => {
        input.addEventListener('input', function() {
            let v = this.value.replace(/\D/g, '').slice(0, 11);
            if (v.length > 6) v = v.replace(/^(\d{2})(\d{5})(\d+)/, '($1) $2-$3');
            else if (v.length > 2) v = v.replace(/^(\d{2})(\d+)/, '($1) $2');
            else if (v.length > 0) v = v.replace(/^(\d+)/, '($1');
            this.value = v;
        });
    });

    // Botão "+" nos cards do cardápio: adiciona direto ao carrinho.
    // Produtos com adicionais abrem a página de detalhe.
    const cartBar = document.getElementById('cart-bar');
    const cartCount = document.getElementById('cart-count');
    const cartTotal = document.getElementById('cart-total');

    function formatarBRL(valor) {
        return 'R$ ' + Number(valor).toFixed(2).replace('.', ',');
    }

    function atualizarSacola(count, subtotal) {
        if (cartCount) cartCount.textContent = count;
        if (cartTotal) cartTotal.textContent = formatarBRL(subtotal);
        if (cartBar && count > 0) cartBar.style.display = '';
    }

    document.querySelectorAll('.product-card__add[data-add-produto]').forEach(btn => {
        btn.addEventListener('click', async e => {
            e.preventDefault();
            e.stopPropagation();

            const detalheUrl = btn.getAttribute('data-detalhe-url');

            if (typeof LOJA_ABERTA !== 'undefined' && !LOJA_ABERTA) {
                alert('A loja está fechada no momento.');
                return;
            }

            // Com adicionais: vai para a tela de detalhe escolher opções.
            if (btn.getAttribute('data-tem-adicionais') === '1') {
                if (detalheUrl) window.location.href = detalheUrl;
                return;
            }

            if (btn.classList.contains('is-loading')) return;
            btn.classList.add('is-loading');
            btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span>';

            try {
                const fd = new FormData();
                fd.append('produto_id', btn.getAttribute('data-add-produto'));
                fd.append('quantidade', '1');
                fd.append('csrfmiddlewaretoken', CSRF_TOKEN);

                const resp = await fetch(`/${LOJA_SLUG}/carrinho/adicionar/`, {
                    method: 'POST',
                    body: fd,
                    headers: { 'X-CSRFToken': CSRF_TOKEN },
                });
                const data = await resp.json();

                if (data.success) {
                    atualizarSacola(data.count, data.subtotal);
                    btn.classList.remove('is-loading');
                    btn.classList.add('is-done');
                    btn.innerHTML = '<i class="bi bi-check-lg"></i>';
                    setTimeout(() => {
                        btn.classList.remove('is-done');
                        btn.innerHTML = '<i class="bi bi-plus-lg"></i>';
                    }, 1200);
                } else if (detalheUrl) {
                    window.location.href = detalheUrl;
                } else {
                    alert(data.error || 'Não foi possível adicionar.');
                    btn.classList.remove('is-loading');
                    btn.innerHTML = '<i class="bi bi-plus-lg"></i>';
                }
            } catch (err) {
                btn.classList.remove('is-loading');
                btn.innerHTML = '<i class="bi bi-plus-lg"></i>';
                if (detalheUrl) window.location.href = detalheUrl;
            }
        });
    });
})();

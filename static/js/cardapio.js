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
})();

/** Painel admin — menu mobile */
(function() {
    'use strict';

    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebar-overlay');
    const btnToggle = document.getElementById('btn-menu-toggle');
    const btnMenuBottom = document.getElementById('btn-menu-bottom');

    function openMenu() {
        if (sidebar) sidebar.classList.add('open');
        if (overlay) overlay.classList.add('show');
        document.body.style.overflow = 'hidden';
    }

    function closeMenu() {
        if (sidebar) sidebar.classList.remove('open');
        if (overlay) overlay.classList.remove('show');
        document.body.style.overflow = '';
    }

    function toggleMenu() {
        if (sidebar && sidebar.classList.contains('open')) closeMenu();
        else openMenu();
    }

    if (btnToggle) btnToggle.addEventListener('click', toggleMenu);
    if (btnMenuBottom) {
        btnMenuBottom.addEventListener('click', function(e) {
            e.preventDefault();
            toggleMenu();
        });
    }
    if (overlay) overlay.addEventListener('click', closeMenu);

    // Fecha menu ao clicar em um link
    if (sidebar) {
        sidebar.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', closeMenu);
        });
    }
})();

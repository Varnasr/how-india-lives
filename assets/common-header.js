/* ==========================================================================
   ImpactMojo — Common Header (single source of truth)
   Injects this site's own navigation into <div id="im-common-header"></div>,
   wires the phone menu and the language switch, and marks the current page.
   The ImpactMojo bar above it (assets/site-chrome) holds the links to the
   rest of ImpactMojo, the theme and the reading font.
   ========================================================================== */
(function () {
    'use strict';

    var LOGO = 'https://www.impactmojo.in/assets/images/ImpactMojo%20Logo.png';

    // Local (this-site) pages + the parent-ecosystem back-links.
    // Root-absolute hrefs so the header works from any directory (e.g. /m/<id>.html).
    var LOCAL_LINKS = [
        { key: 'nav.atlas', label: 'Atlas', href: '/index.html', match: ['', 'index.html'] },
        { key: 'nav.interactive', label: 'Interactive', href: '/explore.html', match: ['explore.html'] },
        { key: 'nav.stories', label: 'Stories', href: '/stories.html', match: ['stories.html'] },
        { key: 'nav.methodology', label: 'Methodology', href: '/methodology.html', match: ['methodology.html'] }
    ];

    // The year in review is in the bar for a limited time. After this date (the
    // last day it shows, India time) the link is left out and
    // scripts/check_data.py fails until this constant and the page are dealt with.
    var YIR_UNTIL = '2027-01-30';
    var YIR_LINK = { key: 'nav.yir', label: 'Year in review', href: '/year-in-review.html', match: ['year-in-review.html'] };
    if (YIR_UNTIL.charAt(0) === '_' || new Date().toISOString().slice(0, 10) <= YIR_UNTIL) LOCAL_LINKS.push(YIR_LINK);

    /* ── i18n framework (matches the parent site's data-i18n pattern) ── */
    var I18N = {
        'nav.atlas': { en: 'Atlas', hi: 'एटलस' },
        'nav.interactive': { en: 'Interactive', hi: 'इंटरैक्टिव' },
        'nav.stories': { en: 'Stories', hi: 'कहानियाँ' },
        'nav.methodology': { en: 'Methodology', hi: 'पद्धति' },
        'nav.yir': { en: 'Year in review', hi: 'वर्ष की समीक्षा' },
        'logo.tagline': { en: 'An ImpactMojo library', hi: 'इम्पैक्टमोजो का एक संग्रह' },
        'lang.toggle': { en: 'हिन्दी', hi: 'EN' }
    };
    var IM = window.IM = window.IM || {};
    IM.lang = localStorage.getItem('im-lang') || 'en';
    function dict() { return Object.assign({}, I18N, window.IM_I18N || {}); }
    IM.t = function (key) { var e = dict()[key] || {}; return e[IM.lang] || e.en || key; };
    IM.applyI18n = function (root) {
        var scope = root || document;
        scope.querySelectorAll('[data-i18n]').forEach(function (el) {
            var v = IM.t(el.getAttribute('data-i18n'));
            if (v) el.textContent = v;
        });
        document.documentElement.lang = IM.lang;
    };
    IM.setLang = function (l) {
        IM.lang = l;
        localStorage.setItem('im-lang', l);
        IM.applyI18n();
        window.dispatchEvent(new CustomEvent('im:langchange', { detail: l }));
    };

    function currentPage() {
        var p = location.pathname.split('/').pop() || '';
        return p.toLowerCase();
    }

    function isActive(link) {
        var page = currentPage();
        return link.match && link.match.indexOf(page) !== -1;
    }

    function svg(inner) {
        return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
            'stroke-linecap="round" stroke-linejoin="round">' + inner + '</svg>';
    }

    function build() {
        var localItems = LOCAL_LINKS.map(function (l) {
            return '<li><a href="' + l.href + '" data-i18n="' + l.key + '"' + (isActive(l) ? ' class="im-active" aria-current="page"' : '') +
                '>' + IM.t(l.key) + '</a></li>';
        }).join('');

        return '' +
        '<nav class="im-nav" aria-label="Primary">' +
            '<a class="im-logo" href="/">' +
                // No aria-label: the accessible name has to contain the words on screen, and
                // "ImpactMojo home" did not contain "How India Lives" (axe, label-content-name-mismatch).
                '<span class="im-mark" aria-hidden="true">' + svg('<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>') + '</span>' +
                '<span class="im-logo-text">' +
                    '<span class="im-logo-main">How India Lives</span>' +
                    '<span class="im-logo-tagline" data-i18n="logo.tagline">' + IM.t('logo.tagline') + '</span>' +
                '</span>' +
            '</a>' +
            '<ul class="im-links" id="im-links">' +
                localItems +
            '</ul>' +
            '<div class="im-actions">' +
                '<button class="im-lang" type="button" title="Switch language" data-i18n="lang.toggle">' + IM.t('lang.toggle') + '</button>' +
                '<button class="im-burger" id="im-burger" type="button" aria-label="Toggle menu" aria-expanded="false">' +
                    '<span></span><span></span><span></span>' +
                '</button>' +
            '</div>' +
        '</nav>';
    }

    function wire(header) {
        // Mobile menu
        var burger = header.querySelector('#im-burger');
        burger.addEventListener('click', function (e) {
            e.stopPropagation();
            var open = header.classList.toggle('im-menu-open');
            burger.setAttribute('aria-expanded', open ? 'true' : 'false');
        });

        // Language toggle
        header.querySelectorAll('.im-lang').forEach(function (lang) {
            lang.addEventListener('click', function () {
                IM.setLang(IM.lang === 'en' ? 'hi' : 'en');
            });
        });
    }

    function init() {
        var mount = document.getElementById('im-common-header');
        if (!mount) return;
        mount.innerHTML = build();
        mount.classList.add('im-header');
        // Ensure the header element itself carries the styling class + role.
        mount.setAttribute('role', 'banner');
        wire(mount);
        // Translate the header + any page [data-i18n] elements to the saved language.
        IM.applyI18n();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();

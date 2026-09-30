/* Nerd On Retainer — interactions
   1) reveal-on-scroll  2) nav shrink  3) FAQ accordion  */
(function () {
  'use strict';

  /* ---- 0. Public-site analytics (never runs in the client portal) ---- */
  var measurementId = 'G-7ZQVR7C2HD';
  var host = window.location.hostname;
  var path = window.location.pathname;
  var isProductionHost = /(^|\.)nerdonretainer\.com$/i.test(host);
  var isPortalPath = path.indexOf('/portal') === 0;
  var analyticsEnabled = isProductionHost && !isPortalPath;

  var trackEvent = function (name, parameters) {
    if (!analyticsEnabled || typeof window.gtag !== 'function') return;
    window.gtag('event', name, parameters || {});
  };

  if (analyticsEnabled) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', measurementId);

    var googleTag = document.createElement('script');
    googleTag.async = true;
    googleTag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(measurementId);
    document.head.appendChild(googleTag);

    document.addEventListener('click', function (event) {
      var link = event.target.closest && event.target.closest('a[href]');
      if (!link) return;

      var href = link.getAttribute('href') || '';
      if (href.indexOf('tel:') === 0) {
        trackEvent('click_to_call', { link_location: path });
      } else if (href.indexOf('mailto:') === 0) {
        trackEvent('email_click', { link_location: path });
      } else if (href.indexOf('consultation.html') !== -1) {
        trackEvent('consultation_cta_click', { link_location: path });
      } else if (href.indexOf('#pricing') !== -1) {
        trackEvent('pricing_click', { link_location: path });
      }
    });

    var pricing = document.getElementById('pricing');
    if (pricing && 'IntersectionObserver' in window) {
      var pricingObserver = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) {
          trackEvent('pricing_view');
          pricingObserver.disconnect();
        }
      }, { threshold: 0.35 });
      pricingObserver.observe(pricing);
    }

    var serviceMatch = path.match(/\/services\/([^/]+)\.html$/);
    if (serviceMatch) {
      trackEvent('service_page_view', { service: serviceMatch[1] });
    }
  }

  /* ---- 1. Reveal on scroll ---- */
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          var d = e.target.getAttribute('data-reveal-delay') || 0;
          e.target.style.transitionDelay = d + 'ms';
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  }

  /* ---- 2. Nav shrink on scroll ---- */
  var nav = document.querySelector('[data-nav]');
  if (nav) {
    var onScroll = function () {
      if (window.scrollY > 24) nav.classList.add('scrolled');
      else nav.classList.remove('scrolled');
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ---- 3. FAQ accordion (one open at a time) ---- */
  var faq = document.querySelector('[data-faq]');
  if (faq) {
    var items = Array.prototype.slice.call(faq.querySelectorAll('.faq-item'));

    var setOpen = function (item, open) {
      var panel = item.querySelector('.faq-a');
      var sign = item.querySelector('.faq-sign');
      if (open) {
        item.classList.add('is-open');
        panel.style.maxHeight = panel.firstElementChild.offsetHeight + 'px';
        sign.textContent = '–'; /* – */
      } else {
        item.classList.remove('is-open');
        panel.style.maxHeight = '0px';
        sign.textContent = '+';
      }
    };

    items.forEach(function (item) {
      var btn = item.querySelector('.faq-q');
      btn.addEventListener('click', function () {
        var isOpen = item.classList.contains('is-open');
        items.forEach(function (other) { if (other !== item) setOpen(other, false); });
        setOpen(item, !isOpen);
      });
    });

    /* initialise: open whichever item ships with .is-open, closed otherwise */
    items.forEach(function (item) { setOpen(item, item.classList.contains('is-open')); });
    /* keep the open panel sized correctly after resize */
    window.addEventListener('resize', function () {
      var open = faq.querySelector('.faq-item.is-open .faq-a');
      if (open) open.style.maxHeight = open.firstElementChild.offsetHeight + 'px';
    }, { passive: true });
  }

  /* ---- 4. Static consultation form mailto helper ---- */
  var consultationForm = document.querySelector('[data-consultation-form]');
  if (consultationForm) {
    consultationForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var data = new FormData(consultationForm);
      trackEvent('generate_lead', {
        method: 'email_consultation',
        service_interest: data.get('need') || 'not_selected'
      });
      var subject = 'Consultation request - Nerd On Retainer';
      var body = [
        'Name: ' + (data.get('name') || ''),
        'Email: ' + (data.get('email') || ''),
        'Company: ' + (data.get('company') || ''),
        'Need: ' + (data.get('need') || ''),
        '',
        'Context:',
        data.get('message') || ''
      ].join('\n');
      window.location.href = 'mailto:hello@nerdonretainer.com?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    });
  }

  /* ---- 5. Portal gateway placeholder ---- */
  var portalForm = document.querySelector('[data-portal-form]');
  if (portalForm) {
    portalForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var note = document.querySelector('[data-portal-note]');
      if (note) {
        note.textContent = 'Portal login is being connected. Email hello@nerdonretainer.com and we will get you access.';
      }
    });
  }
})();

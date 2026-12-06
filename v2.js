/* Nerd On Retainer — v2 shared behaviour */
(function () {
  'use strict';
  var body = document.body;

  // Drawer
  var open = document.querySelector('[data-open]');
  var scrim = document.querySelector('[data-close]');
  if (open) { open.addEventListener('click', function () { body.classList.add('open'); }); }
  if (scrim) { scrim.addEventListener('click', function () { body.classList.remove('open'); }); }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { body.classList.remove('open'); }
  });

  // Plan chips (home only)
  var amt = document.getElementById('amt');
  var per = document.getElementById('per');
  var blurb = document.getElementById('blurb');
  var plans = document.querySelectorAll('[data-plan]');
  if (amt && plans.length) {
    Array.prototype.forEach.call(plans, function (c) {
      c.addEventListener('click', function () {
        Array.prototype.forEach.call(plans, function (o) {
          o.classList.remove('on');
          o.removeAttribute('aria-selected');
        });
        c.classList.add('on');
        c.setAttribute('aria-selected', 'true');
        amt.textContent = c.dataset.amt;
        per.innerHTML = c.dataset.per;
        blurb.innerHTML = c.dataset.blurb;
      });
    });
  }

  // Horizontal scrollers
  Array.prototype.forEach.call(document.querySelectorAll('[data-scroll]'), function (b) {
    b.addEventListener('click', function () {
      var sc = document.getElementById(b.dataset.target || 'scroller');
      if (sc) { sc.scrollBy({ left: 226 * parseInt(b.dataset.scroll, 10), behavior: 'smooth' }); }
    });
  });

  // Topbar search -> prefill the consultation form
  var msg = document.getElementById('message');
  if (msg) {
    try {
      var q = new URLSearchParams(location.search).get('q');
      if (q && !msg.value) {
        msg.value = q;
        msg.focus();
        msg.setSelectionRange(q.length, q.length);
      }
    } catch (e) { /* older browser: no prefill, form still works */ }
  }

  // Year
  var yr = document.getElementById('yr');
  if (yr) { yr.textContent = new Date().getFullYear(); }
})();

/* Nerd On Retainer - booking widget.
 *
 * Talks to the `booking` Edge Function and nothing else. No key, no Supabase
 * client, no third-party script: the page stays static and the diary stays
 * private.
 *
 * Every time on screen is rendered in the visitor's own timezone, because the
 * single most common way a booking tool wastes someone's morning is showing
 * them a time that is not theirs. Lee's timezone is shown underneath when the
 * two differ.
 */
(function () {
  'use strict';

  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function tzName() {
    try { return Intl.DateTimeFormat().resolvedOptions().timeZone || ''; }
    catch (e) { return ''; }
  }

  function fmt(iso, opts, zone) {
    var o = Object.assign({}, opts);
    if (zone) { o.timeZone = zone; }
    try { return new Intl.DateTimeFormat('en-US', o).format(new Date(iso)); }
    catch (e) { return new Date(iso).toLocaleString(); }
  }

  var timeOf = function (iso, zone) {
    return fmt(iso, { hour: 'numeric', minute: '2-digit' }, zone);
  };
  var longOf = function (iso, zone) {
    return fmt(iso, {
      weekday: 'long', month: 'long', day: 'numeric',
      hour: 'numeric', minute: '2-digit', timeZoneName: 'short'
    }, zone);
  };
  /* A stable y-m-d key in a given zone, for grouping slots into days. */
  function dayKey(iso, zone) {
    return fmt(iso, { year: 'numeric', month: '2-digit', day: '2-digit' }, zone);
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) { n.className = cls; }
    if (text != null) { n.textContent = text; }
    return n;
  }

  function post(api, payload) {
    return fetch(api, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        return { status: r.status, body: j };
      });
    });
  }

  /* ---------------------------------------------------------------- picker
   * Renders day chips and the times inside the chosen day. Calls back with
   * the chosen ISO instant. Shared by the booking panel and the manage page.
   */
  function Picker(mount, slots, zone, onPick) {
    var days = [];
    var byDay = {};
    slots.forEach(function (iso) {
      var k = dayKey(iso, zone);
      if (!byDay[k]) { byDay[k] = []; days.push(k); }
      byDay[k].push(iso);
    });

    if (!days.length) {
      mount.appendChild(el('p', 'bk-empty',
        'No free slots in the next few weeks. Email LBird@nerdonretainer.com and we will find one.'));
      return;
    }

    var strip = el('div', 'bk-days');
    var times = el('div', 'bk-times');
    mount.appendChild(strip);
    mount.appendChild(times);

    function drawTimes(k) {
      times.innerHTML = '';
      byDay[k].forEach(function (iso) {
        var b = el('button', 'bk-time', timeOf(iso, zone));
        b.type = 'button';
        b.addEventListener('click', function () {
          Array.prototype.forEach.call(times.querySelectorAll('.bk-time'), function (o) {
            o.classList.remove('on');
          });
          b.classList.add('on');
          onPick(iso);
        });
        times.appendChild(b);
      });
    }

    days.forEach(function (k, i) {
      var first = byDay[k][0];
      var d = new Date(first);
      var chip = el('button', 'bk-day');
      chip.type = 'button';
      chip.appendChild(el('span', 'bk-day-dow', fmt(first, { weekday: 'short' }, zone)));
      chip.appendChild(el('span', 'bk-day-num', fmt(first, { day: 'numeric' }, zone)));
      chip.appendChild(el('span', 'bk-day-mon',
        MONTHS[parseInt(fmt(first, { month: 'numeric' }, zone), 10) - 1]));
      chip.addEventListener('click', function () {
        Array.prototype.forEach.call(strip.querySelectorAll('.bk-day'), function (o) {
          o.classList.remove('on');
        });
        chip.classList.add('on');
        drawTimes(k);
        onPick(null);
      });
      strip.appendChild(chip);
      if (i === 0) { chip.classList.add('on'); drawTimes(k); }
      void d;
    });
  }

  function notice(mount, kind, text) {
    var old = mount.querySelector('.bk-note');
    if (old) { old.remove(); }
    if (!text) { return; }
    var n = el('p', 'bk-note bk-note-' + kind, text);
    mount.appendChild(n);
  }

  /* ------------------------------------------------------------ book panel */
  function initBooking(root) {
    var api = root.dataset.api;
    var body = root.querySelector('[data-bk-body]');
    if (!api || !body) { return; }
    var zone = tzName();
    var chosen = null;

    body.innerHTML = '';
    body.appendChild(el('p', 'bk-loading', 'Loading times...'));

    fetch(api + (api.indexOf('?') === -1 ? '?' : '&') + 'action=slots')
      .then(function (r) { return r.json(); })
      .then(function (d) {
        body.innerHTML = '';
        var mine = d.timezone || '';

        var picker = el('div', 'bk-picker');
        body.appendChild(picker);

        var zl = el('p', 'bk-zone', zone
          ? 'Times shown in your timezone (' + zone.replace(/_/g, ' ') + ').'
          : 'Times shown in your local timezone.');
        body.appendChild(zl);

        var form = el('form', 'bk-form');
        form.hidden = true;
        form.innerHTML =
          '<div class="bk-chosen" data-bk-chosen></div>' +
          '<div class="field"><label for="bk-name">Name</label>' +
          '<input id="bk-name" name="name" type="text" autocomplete="name" required maxlength="120"></div>' +
          '<div class="field"><label for="bk-email">Email</label>' +
          '<input id="bk-email" name="email" type="email" autocomplete="email" required maxlength="254"></div>' +
          '<div class="field"><label for="bk-company">Company</label>' +
          '<input id="bk-company" name="company" type="text" autocomplete="organization" maxlength="160"></div>' +
          '<div class="field"><label for="bk-notes">What do you need?</label>' +
          '<textarea id="bk-notes" name="notes" rows="4" maxlength="2000" required ' +
          'placeholder="What are you trying to build, fix or automate?"></textarea></div>' +
          '<div class="bk-pot" aria-hidden="true">' +
          '<label for="bk-website">Leave this empty</label>' +
          '<input id="bk-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>' +
          '<button class="btn btn-fill" type="submit">Book the call</button>';
        body.appendChild(form);

        var chosenBox = form.querySelector('[data-bk-chosen]');
        var submit = form.querySelector('button[type=submit]');

        Picker(picker, d.slots || [], zone, function (iso) {
          chosen = iso;
          form.hidden = !iso;
          if (!iso) { return; }
          chosenBox.innerHTML = '';
          chosenBox.appendChild(el('strong', null, longOf(iso, zone)));
          if (mine && mine !== zone) {
            chosenBox.appendChild(el('span', 'bk-alt', 'Lee: ' + longOf(iso, mine)));
          }
        });

        form.addEventListener('submit', function (e) {
          e.preventDefault();
          if (!chosen) { return; }
          var fd = new FormData(form);
          submit.disabled = true;
          submit.textContent = 'Booking...';
          notice(form, 'err', '');

          post(api, {
            action: 'create',
            startsAt: chosen,
            name: fd.get('name'),
            email: fd.get('email'),
            company: fd.get('company'),
            notes: fd.get('notes'),
            website: fd.get('website'),
            tz: zone,
            source: location.pathname
          }).then(function (res) {
            if (res.status === 200 && res.body.ok) {
              if (window.gtag) {
                window.gtag('event', 'generate_lead', { method: 'booking' });
              }
              body.innerHTML = '';
              var done = el('div', 'bk-done');
              done.appendChild(el('div', 'bk-tick', '✓'));
              done.appendChild(el('h3', null, 'Booked.'));
              done.appendChild(el('p', null, longOf(res.body.startsAt, zone)));
              done.appendChild(el('p', 'bk-sub',
                'A confirmation is on its way, with a calendar invite attached.'));
              var mg = el('a', 'bk-manage', 'Move it or cancel');
              mg.href = res.body.manageUrl;
              done.appendChild(mg);
              body.appendChild(done);
              return;
            }
            submit.disabled = false;
            submit.textContent = 'Book the call';
            notice(form, 'err', res.body.message ||
              'That did not go through. Try again, or email LBird@nerdonretainer.com.');
            // The slot list is stale once someone else takes one.
            if (res.body.error === 'taken') { setTimeout(function () { initBooking(root); }, 1400); }
          }).catch(function () {
            submit.disabled = false;
            submit.textContent = 'Book the call';
            notice(form, 'err', 'No connection. Try again in a moment.');
          });
        });
      })
      .catch(function () {
        body.innerHTML = '';
        body.appendChild(el('p', 'bk-empty',
          'The calendar did not load. Email LBird@nerdonretainer.com and we will sort a time.'));
      });
  }

  /* ----------------------------------------------------------- manage page */
  function initManage(root) {
    var api = root.dataset.api;
    var token = new URLSearchParams(location.search).get('t') || '';
    root.innerHTML = '';

    if (!api || !/^[a-f0-9]{64}$/.test(token)) {
      root.appendChild(el('p', 'bk-empty',
        'That link is not valid. Check the one in your confirmation email.'));
      return;
    }
    root.appendChild(el('p', 'bk-loading', 'Looking up your call...'));
    var zone = tzName();

    post(api, { action: 'lookup', token: token }).then(function (res) {
      root.innerHTML = '';
      if (res.status !== 200 || !res.body.ok) {
        root.appendChild(el('p', 'bk-empty',
          'We could not find that booking. It may already be cancelled.'));
        return;
      }
      var d = res.body;

      if (d.status === 'cancelled') {
        root.appendChild(el('h2', null, 'That call is cancelled.'));
        root.appendChild(el('p', 'bk-sub', 'Nothing is owed and nothing is held.'));
        var again = el('a', 'btn btn-fill', 'Book another time');
        again.href = 'consultation.html';
        root.appendChild(again);
        return;
      }

      root.appendChild(el('h2', null, 'Your call with Lee'));
      root.appendChild(el('p', 'bk-when', longOf(d.startsAt, zone)));
      if (d.timezone && d.timezone !== zone) {
        root.appendChild(el('p', 'bk-sub', 'Lee: ' + longOf(d.startsAt, d.timezone)));
      }

      var actions = el('div', 'bk-actions');
      var moveBtn = el('button', 'btn btn-fill', 'Move it');
      moveBtn.type = 'button';
      var killBtn = el('button', 'btn btn-ghost', 'Cancel the call');
      killBtn.type = 'button';
      actions.appendChild(moveBtn);
      actions.appendChild(killBtn);
      root.appendChild(actions);

      var movePanel = el('div', 'bk-move');
      movePanel.hidden = true;
      root.appendChild(movePanel);

      moveBtn.addEventListener('click', function () {
        if (!movePanel.hidden) { movePanel.hidden = true; return; }
        movePanel.hidden = false;
        movePanel.innerHTML = '';
        movePanel.appendChild(el('h3', null, 'Pick a new time'));
        var picker = el('div', 'bk-picker');
        movePanel.appendChild(picker);
        var confirm = el('button', 'btn btn-fill', 'Move it here');
        confirm.type = 'button';
        confirm.disabled = true;
        movePanel.appendChild(confirm);
        var next = null;

        Picker(picker, d.slots || [], zone, function (iso) {
          next = iso;
          confirm.disabled = !iso;
        });

        confirm.addEventListener('click', function () {
          if (!next) { return; }
          confirm.disabled = true;
          confirm.textContent = 'Moving...';
          post(api, { action: 'reschedule', token: token, startsAt: next, tz: zone })
            .then(function (r2) {
              if (r2.status === 200 && r2.body.ok) {
                location.href = r2.body.manageUrl;
                return;
              }
              confirm.disabled = false;
              confirm.textContent = 'Move it here';
              notice(movePanel, 'err', r2.body.message || 'That did not work. Try another time.');
            });
        });
      });

      killBtn.addEventListener('click', function () {
        if (!window.confirm('Cancel this call? You can always book another.')) { return; }
        killBtn.disabled = true;
        killBtn.textContent = 'Cancelling...';
        post(api, { action: 'cancel', token: token }).then(function () {
          location.reload();
        });
      });
    }).catch(function () {
      root.innerHTML = '';
      root.appendChild(el('p', 'bk-empty', 'No connection. Refresh and try again.'));
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    var b = document.querySelector('[data-booking]');
    if (b) { initBooking(b); }
    var m = document.querySelector('[data-booking-manage]');
    if (m) { initManage(m); }
  });
})();

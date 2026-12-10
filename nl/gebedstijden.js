/* QuranlyHub gebedstijden tool. Same maths as tools/nl/praytimes.py (PrayTimes.org, angle-based high latitude). */
(function () {
  var D = Math.PI / 180;
  var METHODS = { mwl: [18, 17], isna: [15, 15], uoif: [12, 12] };
  var KEYS = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'];
  var NAMES = { fajr: 'Fajr', sunrise: 'Shuruq', dhuhr: 'Dhuhr', asr: 'Asr', maghrib: 'Maghrib', isha: 'Isha' };
  function fix(a, b) { a = a - b * Math.floor(a / b); return a < 0 ? a + b : a; }
  function sun(jd) {
    var d = jd - 2451545.0, g = fix(357.529 + 0.98560028 * d, 360), q = fix(280.459 + 0.98564736 * d, 360);
    var L = fix(q + 1.915 * Math.sin(g * D) + 0.020 * Math.sin(2 * g * D), 360), e = 23.439 - 0.00000036 * d;
    var RA = Math.atan2(Math.cos(e * D) * Math.sin(L * D), Math.cos(L * D)) / D / 15;
    return { decl: Math.asin(Math.sin(e * D) * Math.sin(L * D)) / D, eqt: q / 15 - fix(RA, 24) };
  }
  function julian(y, m, d) {
    if (m <= 2) { y -= 1; m += 12; }
    var A = Math.floor(y / 100), B = 2 - A + Math.floor(A / 4);
    return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + d + B - 1524.5;
  }
  function calc(y, m, d, lat, lon, method, asrF) {
    var fa = METHODS[method][0], ia = METHODS[method][1];
    var jd0 = julian(y, m, d) - lon / (15 * 24);
    function mid(t) { return fix(12 - sun(jd0 + t).eqt, 24); }
    function ang(a, t, ccw) {
      var s = sun(jd0 + t), noon = mid(t);
      var x = (-Math.sin(a * D) - Math.sin(s.decl * D) * Math.sin(lat * D)) / (Math.cos(s.decl * D) * Math.cos(lat * D));
      if (Math.abs(x) > 1) return null;
      var T = Math.acos(x) / D / 15; return ccw ? noon - T : noon + T;
    }
    function asr(f, t) { var s = sun(jd0 + t); return ang(-Math.atan(1 / (f + Math.tan(Math.abs(lat - s.decl) * D))) / D, t, false); }
    var t = { fajr: ang(fa, 5 / 24, true), sunrise: ang(0.833, 6 / 24, true), dhuhr: mid(12 / 24), asr: asr(asrF, 13 / 24), sunset: ang(0.833, 18 / 24, false), isha: ang(ia, 18 / 24, false) };
    var night = fix(t.sunrise - t.sunset, 24);
    var pf = fa / 60 * night; if (t.fajr === null || fix(t.sunrise - t.fajr, 24) > pf) t.fajr = t.sunrise - pf;
    var pi = ia / 60 * night; if (t.isha === null || fix(t.isha - t.sunset, 24) > pi) t.isha = t.sunset + pi;
    t.maghrib = t.sunset;
    var out = {}, base = Date.UTC(y, m - 1, d);
    KEYS.forEach(function (k) { out[k] = new Date(base + Math.round((t[k] - lon / 15) * 60) * 60000); });
    return out;
  }
  var fmt = new Intl.DateTimeFormat('nl-NL', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Europe/Amsterdam' });
  var MAB = ['jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec'], WD = ['zo','ma','di','wo','do','vr','za'];
  var fmtDay = { format: function (d) { return WD[d.getUTCDay()] + ' ' + d.getUTCDate() + ' ' + MAB[d.getUTCMonth()]; } };
  function hm(dt) { return fmt.format(dt); }
  function todayParts() {
    var p = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Amsterdam', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date()).split('-');
    return [+p[0], +p[1], +p[2]];
  }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  /* City tool */
  document.querySelectorAll('.pt-tool').forEach(function (tool) {
    var lat = +tool.dataset.lat, lon = +tool.dataset.lon;
    var mSel = tool.querySelector('.pt-method'), aSel = tool.querySelector('.pt-asr'), monthIn = tool.querySelector('.pt-month');
    var saved = store('pt-method'); if (saved && METHODS[saved] && mSel) mSel.value = saved;
    var savedA = store('pt-asr'); if (savedA && aSel) aSel.value = savedA;
    var tp = todayParts();
    if (monthIn) monthIn.value = tp[0] + '-' + String(tp[1]).padStart(2, '0');
    function render() {
      var method = mSel ? mSel.value : 'mwl', asrF = aSel ? +aSel.value : 1;
      var t = calc(tp[0], tp[1], tp[2], lat, lon, method, asrF);
      KEYS.forEach(function (k) { var el = tool.querySelector('[data-k="' + k + '"]'); if (el) el.textContent = hm(t[k]); });
      var dEl = tool.querySelector('.pt-date'); if (dEl) dEl.textContent = new Intl.DateTimeFormat('nl-NL', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Amsterdam' }).format(new Date());
      var now = new Date(), next = null;
      KEYS.forEach(function (k) { if (k !== 'sunrise' && !next && t[k] > now) next = k; });
      var nEl = tool.querySelector('.pt-next');
      if (nEl) {
        tool.querySelectorAll('.pt-cell').forEach(function (c) { c.classList.remove('is-next'); });
        if (next) {
          var mins = Math.round((t[next] - now) / 60000);
          var h = Math.floor(mins / 60), mm = mins % 60;
          nEl.textContent = 'Volgende gebed: ' + NAMES[next] + ' om ' + hm(t[next]) + ' (over ' + (h ? h + ' u ' : '') + mm + ' min)';
          var c = tool.querySelector('[data-k="' + next + '"]'); if (c) c.parentNode.classList.add('is-next');
        } else nEl.textContent = 'Alle gebeden van vandaag zijn voorbij. Morgen begint Fajr weer vroeg in de ochtend.';
      }
      var tb = tool.querySelector('.pt-month-body');
      if (tb && monthIn && monthIn.value) {
        var ym = monthIn.value.split('-'), Y = +ym[0], M = +ym[1], n = new Date(Date.UTC(Y, M, 0)).getUTCDate(), rows = '';
        for (var d = 1; d <= n; d++) {
          var r = calc(Y, M, d, lat, lon, method, asrF), isToday = (Y === tp[0] && M === tp[1] && d === tp[2]);
          rows += '<tr' + (isToday ? ' class="is-today"' : '') + '><th scope="row">' + fmtDay.format(new Date(Date.UTC(Y, M - 1, d, 12))) + '</th>' + KEYS.map(function (k) { return '<td>' + hm(r[k]) + '</td>'; }).join('') + '</tr>';
        }
        tb.innerHTML = rows;
        var cap = tool.querySelector('.pt-month-cap'); if (cap) cap.textContent = new Intl.DateTimeFormat('nl-NL', { month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(Date.UTC(Y, M - 1, 15)));
      }
    }
    [mSel, aSel, monthIn].forEach(function (el) { if (el) el.addEventListener('change', function () { if (el === mSel) store('pt-method', mSel.value); if (el === aSel) store('pt-asr', aSel.value); render(); }); });
    var pb = tool.querySelector('.pt-print'); if (pb) pb.addEventListener('click', function () { window.print(); });
    render(); setInterval(render, 60000);
  });

  /* Hub table: today's times for every city */
  document.querySelectorAll('.pt-hub').forEach(function (hub) {
    var tp = todayParts(), mSel = hub.querySelector('.pt-method');
    var saved = store('pt-method'); if (saved && METHODS[saved] && mSel) mSel.value = saved;
    function render() {
      var method = mSel ? mSel.value : 'mwl';
      hub.querySelectorAll('tr[data-lat]').forEach(function (tr) {
        var t = calc(tp[0], tp[1], tp[2], +tr.dataset.lat, +tr.dataset.lon, method, 1);
        KEYS.forEach(function (k) { var td = tr.querySelector('[data-k="' + k + '"]'); if (td) td.textContent = hm(t[k]); });
      });
      var dEl = hub.querySelector('.pt-date'); if (dEl) dEl.textContent = new Intl.DateTimeFormat('nl-NL', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Amsterdam' }).format(new Date());
    }
    if (mSel) mSel.addEventListener('change', function () { store('pt-method', mSel.value); render(); });
    render();
  });

  /* Ramadan table: fixed date range, method switch */
  document.querySelectorAll('.pt-ramadan').forEach(function (box) {
    var lat = +box.dataset.lat, lon = +box.dataset.lon, start = box.dataset.start.split('-').map(Number), days = +box.dataset.days;
    var mSel = box.querySelector('.pt-method'), imsak = box.querySelector('.pt-imsak');
    var saved = store('pt-method'); if (saved && METHODS[saved] && mSel) mSel.value = saved;
    var tp = todayParts();
    function render() {
      var method = mSel ? mSel.value : 'mwl', off = imsak ? +imsak.value : 0, rows = '';
      for (var i = 0; i < days; i++) {
        var dd = new Date(Date.UTC(start[0], start[1] - 1, start[2] + i)), Y = dd.getUTCFullYear(), M = dd.getUTCMonth() + 1, Dd = dd.getUTCDate();
        var r = calc(Y, M, Dd, lat, lon, method, 1), sahur = new Date(r.fajr.getTime() - off * 60000), len = Math.round((r.maghrib - sahur) / 60000);
        var isToday = (Y === tp[0] && M === tp[1] && Dd === tp[2]);
        rows += '<tr' + (isToday ? ' class="is-today"' : '') + '><td>' + (i + 1) + '</td><th scope="row">' + fmtDay.format(new Date(Date.UTC(Y, M - 1, Dd, 12))) + '</th><td>' + hm(sahur) + '</td><td>' + hm(r.fajr) + '</td><td>' + hm(r.maghrib) + '</td><td>' + hm(r.isha) + '</td><td>' + Math.floor(len / 60) + ' u ' + String(len % 60).padStart(2, '0') + '</td></tr>';
      }
      box.querySelector('.pt-ram-body').innerHTML = rows;
    }
    [mSel, imsak].forEach(function (el) { if (el) el.addEventListener('change', function () { if (el === mSel) store('pt-method', mSel.value); render(); }); });
    var pb = box.querySelector('.pt-print'); if (pb) pb.addEventListener('click', function () { window.print(); });
    render();
  });
})();

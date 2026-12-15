/* Prayer times tool UI. Needs prayer-times.js (PrayerEngine) and us-cities.js (PT_CITIES, PT_STATES).
   Everything runs in the browser. Nothing about the visitor's location is sent anywhere. */
(function () {
  'use strict';
  var E = window.PrayerEngine, CITIES = window.PT_CITIES, STATES = window.PT_STATES;
  var root = document.getElementById('pt-tool');
  if (!E || !CITIES || !root) return;

  var $ = function (id) { return document.getElementById(id); };
  // Optional page config: {method, dualAsr, chips, defaultCity, key, tz}
  var CFG = window.PT_CONFIG || {};
  var KEY = CFG.key || 'pt.v1';
  var PRAYERS = [
    ['fajr', 'Fajr', 'Dawn'], ['sunrise', 'Sunrise', 'Fajr ends'], ['dhuhr', 'Dhuhr', 'Midday'],
    ['asr', 'Asr', 'Afternoon'], ['maghrib', 'Maghrib', 'Sunset'], ['isha', 'Isha', 'Night']
  ];
  var ORDER = ['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'];
  if (CFG.dualAsr) PRAYERS.splice(4, 0, ['asrh', 'Asr (Hanafi)', 'Later Asr']);
  var NAMES = {}; PRAYERS.forEach(function (p) { NAMES[p[0]] = p[1]; });
  var TZ_DEFAULT = {
    'America/New_York': 'new-york-ny', 'America/Chicago': 'chicago-il', 'America/Denver': 'denver-co',
    'America/Los_Angeles': 'los-angeles-ca', 'America/Phoenix': 'phoenix-az', 'America/Anchorage': 'anchorage-ak',
    'Pacific/Honolulu': 'honolulu-hi', 'America/Detroit': 'detroit-mi', 'America/Indiana/Indianapolis': 'indianapolis-in',
    'America/Boise': 'boise-id', 'America/Kentucky/Louisville': 'louisville-ky'
  };
  var CHIPS = CFG.chips || ['new-york-ny', 'los-angeles-ca', 'chicago-il', 'houston-tx', 'dallas-tx', 'dearborn-mi', 'philadelphia-pa', 'tampa-fl', 'atlanta-ga'];

  var byId = {}; CITIES.forEach(function (c) { byId[c[0]] = { id: c[0], name: c[1], st: c[2], lat: c[3], lon: c[4], tz: c[5] }; });

  // City pages set window.PT_FORCE_CITY (id) and window.PT_CITY_PAGES ({id: url}): the page keeps its own city
  // and visitors who pick another city with a dedicated page are sent there.
  var FORCE = window.PT_FORCE_CITY && byId[window.PT_FORCE_CITY] ? window.PT_FORCE_CITY : null;
  var PAGES = window.PT_CITY_PAGES || {};

  var state = {
    place: null,            // {id?, name, lat, lon, tz, near?}
    method: CFG.method || 'isna', asr: 'standard', hl: CFG.hl || 'angle', h12: true,
    adj: { fajr: 0, sunrise: 0, dhuhr: 0, asr: 0, asrh: 0, maghrib: 0, isha: 0 },
    dayShift: 0             // days from today at the place
  };
  var timer = null;

  /* ---------- storage ---------- */
  function load() {
    try {
      var s = JSON.parse(localStorage.getItem(KEY) || '{}');
      if (s.method && E.METHODS[s.method]) state.method = s.method;
      if (s.asr === 'hanafi' || s.asr === 'standard') state.asr = s.asr;
      if (s.hl === 'angle' || s.hl === 'seventh') state.hl = s.hl;
      if (typeof s.h12 === 'boolean') state.h12 = s.h12;
      if (s.adj) for (var k in state.adj) { var v = parseInt(s.adj[k], 10); if (isFinite(v)) state.adj[k] = Math.max(-30, Math.min(30, v)); }
      if (s.city && byId[s.city]) state.place = byId[s.city];
      else if (s.geo && isFinite(s.geo.lat) && isFinite(s.geo.lon) && s.geo.tz) state.place = geoPlace(s.geo.lat, s.geo.lon, s.geo.tz);
    } catch (e) {}
  }
  function save() {
    try {
      var p = state.place, o = { method: state.method, asr: state.asr, hl: state.hl, h12: state.h12, adj: state.adj };
      if (FORCE) { var old = JSON.parse(localStorage.getItem(KEY) || '{}'); if (old.city) o.city = old.city; else if (old.geo) o.geo = old.geo; }
      else if (p && p.id) o.city = p.id; else if (p) o.geo = { lat: p.lat, lon: p.lon, tz: p.tz };
      localStorage.setItem(KEY, JSON.stringify(o));
    } catch (e) {}
  }

  /* ---------- time helpers (all in the place's own time zone) ---------- */
  var fmtCache = {};
  function dtf(tz) {
    return fmtCache[tz] || (fmtCache[tz] = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' }));
  }
  function parts(tz, ms) {
    var o = {}; dtf(tz).formatToParts(new Date(ms)).forEach(function (p) { if (p.type !== 'literal') o[p.type] = parseInt(p.value, 10); });
    if (o.hour === 24) o.hour = 0;
    return o;
  }
  function offsetHours(tz, y, m, d) {
    var inst = Date.UTC(y, m - 1, d, 20, 0, 0), p = parts(tz, inst);
    return (Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - inst) / 36e5;
  }
  function placeToday(tz) { var p = parts(tz, Date.now()); return { y: p.year, m: p.month, d: p.day }; }
  function addDays(ymd, n) { var t = new Date(Date.UTC(ymd.y, ymd.m - 1, ymd.d + n)); return { y: t.getUTCFullYear(), m: t.getUTCMonth() + 1, d: t.getUTCDate() }; }
  function daysIn(y, m) { return new Date(Date.UTC(y, m, 0)).getUTCDate(); }

  function timesFor(ymd, p) {
    var tz = offsetHours(p.tz, ymd.y, ymd.m, ymd.d);
    var raw = E.compute(ymd.y, ymd.m, ymd.d, p.lat, p.lon, tz, { method: state.method, asr: CFG.dualAsr ? 'standard' : state.asr, hl: state.hl });
    var rawH = CFG.dualAsr ? E.compute(ymd.y, ymd.m, ymd.d, p.lat, p.lon, tz, { method: state.method, asr: 'hanafi', hl: state.hl }) : null;
    var out = {};
    PRAYERS.forEach(function (x) { var k = x[0]; out[k] = Math.round((k === 'asrh' ? rawH.asr : raw[k]) * 60) + (state.adj[k] || 0); }); // whole minutes after midnight
    return out;
  }
  function fmt(min) {
    min = ((min % 1440) + 1440) % 1440;
    var h = Math.floor(min / 60), m = min % 60, mm = (m < 10 ? '0' : '') + m;
    if (!state.h12) return (h < 10 ? '0' : '') + h + ':' + mm;
    return ((h + 11) % 12 + 1) + ':' + mm + ' ' + (h < 12 ? 'AM' : 'PM');
  }
  function dayLabel(ymd) {
    var d = new Date(Date.UTC(ymd.y, ymd.m - 1, ymd.d, 12));
    return d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
  }
  function hijri(ymd) {
    try {
      return new Intl.DateTimeFormat('en-US-u-ca-islamic-umalqura', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
        .format(new Date(Date.UTC(ymd.y, ymd.m - 1, ymd.d, 12))).replace(/\s*AH$/, '') + ' AH';
    } catch (e) { return ''; }
  }
  function tzName(p, ymd) {
    try {
      var d = new Date(Date.UTC(ymd.y, ymd.m - 1, ymd.d, 20));
      return new Intl.DateTimeFormat('en-US', { timeZone: p.tz, timeZoneName: 'short' }).formatToParts(d).filter(function (x) { return x.type === 'timeZoneName'; })[0].value;
    } catch (e) { return ''; }
  }

  /* ---------- qibla ---------- */
  var KAABA = [21.4225, 39.8262], heading = null, compassOn = false;
  var NOTE0 = 'Measured clockwise from true north. The gold marker shows the direction of the Kaaba.';
  function qibla(lat, lon) {
    var r = Math.PI / 180, la = lat * r, lo = lon * r, kl = KAABA[0] * r, dl = KAABA[1] * r - lo;
    var b = Math.atan2(Math.sin(dl) * Math.cos(kl), Math.cos(la) * Math.sin(kl) - Math.sin(la) * Math.cos(kl) * Math.cos(dl)) / r;
    var a = Math.sin((kl - la) / 2), c = Math.sin(dl / 2);
    var d = 2 * 6371 * Math.asin(Math.sqrt(a * a + Math.cos(la) * Math.cos(kl) * c * c));
    return { deg: (b + 360) % 360, km: d };
  }
  function qName(b) { return ['north', 'north-north-east', 'north-east', 'east-north-east', 'east', 'east-south-east', 'south-east', 'south-south-east', 'south', 'south-south-west', 'south-west', 'west-south-west', 'west', 'west-north-west', 'north-west', 'north-north-west'][Math.round(b / 22.5) % 16]; }
  function renderQibla() {
    if (!$('pt-qibla') || !state.place) return;
    var q = qibla(state.place.lat, state.place.lon);
    $('pt-q-deg').textContent = q.deg.toFixed(1) + '° ' + qName(q.deg);
    $('pt-q-sub').textContent = Math.round(q.km / 1.609344).toLocaleString('en-US') + ' miles (' + Math.round(q.km).toLocaleString('en-US') + ' km) to the Kaaba';
    $('pt-needle').style.transform = 'rotate(' + q.deg.toFixed(1) + 'deg)';
    $('pt-qibla').setAttribute('data-deg', q.deg.toFixed(1));
    applyHeading();
  }
  function applyHeading() {
    var dial = $('pt-dial'), comp = $('pt-compass'), note = $('pt-q-note'); if (!dial) return;
    var q = parseFloat($('pt-qibla').getAttribute('data-deg'));
    if (heading === null) { dial.style.transform = ''; comp.classList.remove('is-aligned'); return; }
    dial.style.transform = 'rotate(' + (-heading).toFixed(1) + 'deg)';
    var diff = Math.abs(((q - heading + 540) % 360) - 180), ok = diff < 5;
    comp.classList.toggle('is-aligned', ok);
    note.innerHTML = ok ? '<span class="pt-q-aligned">You are facing the Qibla.</span>' : 'Turn until the gold marker points to the top of the screen. Phone compasses read magnetic north, so confirm with your masjid\'s mihrab.';
  }
  function onOrient(e) {
    var h = null;
    if (typeof e.webkitCompassHeading === 'number') h = e.webkitCompassHeading;
    else if ((e.absolute || e.type === 'deviceorientationabsolute') && e.alpha !== null) h = (360 - e.alpha) % 360;
    if (h === null || !isFinite(h)) return;
    heading = h; applyHeading();
  }
  function startCompass() {
    var btn = $('pt-q-live');
    var go = function () {
      compassOn = true; btn.textContent = 'Stop phone compass';
      window.addEventListener('deviceorientationabsolute', onOrient, true); window.addEventListener('deviceorientation', onOrient, true);
    };
    if (compassOn) {
      compassOn = false; heading = null; btn.textContent = 'Use phone compass';
      window.removeEventListener('deviceorientationabsolute', onOrient, true); window.removeEventListener('deviceorientation', onOrient, true);
      $('pt-q-note').textContent = NOTE0; applyHeading(); return;
    }
    if (window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === 'function') {
      DeviceOrientationEvent.requestPermission().then(function (r) { if (r === 'granted') go(); else $('pt-q-note').textContent = 'Compass access was not allowed. The bearing above still works with any compass.'; }).catch(function () {});
    } else go();
  }
  if ($('pt-q-live') && 'DeviceOrientationEvent' in window && /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent)) { $('pt-q-live').hidden = false; $('pt-q-live').addEventListener('click', startCompass); }

  /* ---------- places ---------- */
  function geoPlace(lat, lon, tz) {
    var best = null, bd = 1e9;
    CITIES.forEach(function (c) { var d = dist(lat, lon, c[3], c[4]); if (d < bd) { bd = d; best = c; } });
    var near = best && bd < 120 ? best[1] + ', ' + best[2] : '';
    return { name: near ? 'Near ' + near : 'Your location', lat: lat, lon: lon, tz: tz, geo: true };
  }
  function dist(a, b, c, d) {
    var r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) * r / 2), y = (c - a) * r;
    return Math.sqrt(x * x + y * y) * 6371;
  }
  function label(p) { return p.id ? p.name + ', ' + p.st : p.name; }

  /* ---------- render ---------- */
  function render() {
    var p = state.place; if (!p) return;
    var today = placeToday(p.tz), ymd = addDays(today, state.dayShift), isToday = state.dayShift === 0;
    var t = timesFor(ymd, p);

    // times list
    var nowMin = null, nxt = null, cur = null;
    if (isToday) {
      var np = parts(p.tz, Date.now()); nowMin = np.hour * 60 + np.minute + np.second / 60;
      for (var i = 0; i < ORDER.length; i++) { if (t[ORDER[i]] > nowMin) { nxt = ORDER[i]; break; } }
      var passed = ORDER.filter(function (k) { return t[k] <= nowMin; });
      cur = passed.length ? passed[passed.length - 1] : null;
      if (cur === 'isha' && !nxt) { /* after Isha: current stays Isha until the next Fajr */ }
    }
    var rows = '';
    PRAYERS.forEach(function (x) {
      var k = x[0], sun = k === 'sunrise' || k === 'asrh', cls = 'pt-row' + (sun ? ' is-sun' : '') + (k === nxt ? ' is-next' : '') + (k === cur && !sun ? ' is-now' : '');
      var tag = k === nxt ? '<span class="pt-tag">Next</span>' : (k === cur && !sun ? '<span class="pt-tag">Now</span>' : '');
      rows += '<li class="' + cls + '"><span class="pt-row-name"><span>' + x[1] + tag + '</span><small>' + x[2] + '</small></span><span class="pt-row-time">' + fmt(t[k]) + '</span></li>';
    });
    $('pt-rows').innerHTML = rows;

    // banner
    var banner = $('pt-next');
    $('pt-place').innerHTML = '<strong>' + esc(label(p)) + '</strong> · ' + tzName(p, ymd);
    if (isToday) {
      banner.classList.remove('is-other');
      var nk = nxt, nt, label2 = 'Next prayer';
      if (!nk) { // after Isha: tomorrow's Fajr
        var tm = timesFor(addDays(today, 1), p); nk = 'fajr'; nt = tm.fajr + 1440;
      } else nt = t[nk];
      banner.dataset.target = String(nt); banner.dataset.name = NAMES[nk];
      $('pt-next-label').textContent = label2;
      $('pt-next-name').textContent = NAMES[nk];
      $('pt-next-time').textContent = (nt >= 1440 ? 'Tomorrow at ' : 'Today at ') + fmt(nt);
      tick();
    } else {
      banner.classList.add('is-other'); banner.dataset.target = '';
      $('pt-next-label').textContent = 'Viewing';
      $('pt-next-name').textContent = new Date(Date.UTC(ymd.y, ymd.m - 1, ymd.d, 12)).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', timeZone: 'UTC' });
      $('pt-next-time').textContent = 'Press Today to see the next prayer.';
    }

    // date bar
    $('pt-day-main').textContent = dayLabel(ymd);
    $('pt-day-hijri').textContent = hijri(ymd);
    $('pt-today').disabled = isToday;

    // footer + settings view
    $('pt-foot').textContent = E.METHODS[state.method].name + ' · ' + (CFG.dualAsr ? 'Standard and Hanafi Asr' : (state.asr === 'hanafi' ? 'Hanafi' : 'Standard') + ' Asr') + (state.hl === 'seventh' ? ' · One-seventh night rule' : '') + ' · ' +
      p.lat.toFixed(2) + '°, ' + p.lon.toFixed(2) + '° · rounded to the minute';
    $('pt-input').value = p.id ? label(p) : p.name;
    $('pt-clear').classList.toggle('show', !!$('pt-input').value);
    document.querySelectorAll('.pt-chip').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.id === p.id ? 'true' : 'false'); });
    $('pt-method').value = state.method; $('pt-asr').value = state.asr; $('pt-hl').value = state.hl;
    $('pt-h12').setAttribute('aria-pressed', state.h12 ? 'true' : 'false'); $('pt-h24').setAttribute('aria-pressed', state.h12 ? 'false' : 'true');
    PRAYERS.forEach(function (x) { $('pt-adj-' + x[0]).value = state.adj[x[0]]; });
    if ($('pt-month').open) renderMonth();
    renderQibla();
    $('pt-live').textContent = isToday ? (label(p) + '. Next prayer ' + NAMES[nk] + ' at ' + fmt(nt % 1440)) : '';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function tick() {
    var banner = $('pt-next'), target = parseFloat(banner.dataset.target);
    if (!state.place || !isFinite(target)) return;
    var np = parts(state.place.tz, Date.now()), now = np.hour * 60 + np.minute + np.second / 60;
    var left = Math.round((target - now) * 60);
    if (left <= 0) { render(); return; }
    var h = Math.floor(left / 3600), m = Math.floor(left % 3600 / 60), s = left % 60;
    $('pt-count').textContent = (h ? h + 'h ' : '') + (m < 10 && h ? '0' : '') + m + 'm ' + (s < 10 ? '0' : '') + s + 's';
  }
  function startTimer() {
    clearInterval(timer);
    timer = setInterval(function () {
      if (document.hidden) return;
      // new day at the place: refresh the table
      var t = placeToday(state.place.tz), k = t.y + '-' + t.m + '-' + t.d;
      if (render.day && render.day !== k && state.dayShift === 0) { render.day = k; render(); return; }
      render.day = k; tick();
    }, 1000);
  }
  document.addEventListener('visibilitychange', function () { if (!document.hidden && state.place) render(); });

  /* ---------- month table ---------- */
  function monthHTML(forPrint) {
    var p = state.place, base = addDays(placeToday(p.tz), state.dayShift), n = daysIn(base.y, base.m), today = placeToday(p.tz);
    var h = '<table class="pt-mtable"><thead><tr><th scope="col">Day</th>' + PRAYERS.map(function (x) { return '<th scope="col">' + x[1] + '</th>'; }).join('') + '</tr></thead><tbody>';
    for (var d = 1; d <= n; d++) {
      var ymd = { y: base.y, m: base.m, d: d }, t = timesFor(ymd, p);
      var wd = new Date(Date.UTC(ymd.y, ymd.m - 1, d, 12)).getUTCDay();
      var cls = (ymd.y === today.y && ymd.m === today.m && d === today.d ? 'is-today ' : '') + (wd === 5 ? 'is-fri' : '');
      h += '<tr class="' + cls + '"><th scope="row">' + d + ' ' + ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][wd] + '</th>' + PRAYERS.map(function (x) { return '<td>' + fmt(t[x[0]]) + '</td>'; }).join('') + '</tr>';
    }
    return h + '</tbody></table>';
  }
  function monthTitle() {
    var b = addDays(placeToday(state.place.tz), state.dayShift);
    return new Date(Date.UTC(b.y, b.m - 1, 1, 12)).toLocaleDateString('en-US', { month: 'long', year: 'numeric', timeZone: 'UTC' });
  }
  function renderMonth() {
    $('pt-month-title').textContent = 'Prayer times, ' + label(state.place) + ', ' + monthTitle();
    $('pt-month-table').innerHTML = monthHTML();
  }
  function printMonth() {
    var div = document.createElement('div'); div.id = 'pt-print';
    div.innerHTML = '<h1>Prayer times, ' + esc(label(state.place)) + ', ' + monthTitle() + '</h1><p>' + esc($('pt-foot').textContent) + '. Calculated at quranlyhub.org. Confirm with your local masjid.</p>' + monthHTML(true);
    document.body.appendChild(div); document.body.classList.add('pt-printing');
    var done = function () { document.body.classList.remove('pt-printing'); if (div.parentNode) div.parentNode.removeChild(div); window.removeEventListener('afterprint', done); };
    window.addEventListener('afterprint', done); window.print(); setTimeout(function () { if (document.body.classList.contains('pt-printing') && !window.matchMedia('print').matches) done(); }, 1500);
  }

  /* ---------- static timetables on city pages ----------
     The HTML ships a crawlable timetable for the month it was built. If the visitor's month is later, rebuild it live
     (ISNA, standard Asr, 12-hour, no adjustments: the same defaults the HTML was built with). */
  function staticMonth(p, y, m) {
    var n = daysIn(y, m), h = '<table class="pt-mtable"><thead><tr><th scope="col">Day</th>' + PRAYERS.map(function (x) { return '<th scope="col">' + x[1] + '</th>'; }).join('') + '</tr></thead><tbody>';
    for (var d = 1; d <= n; d++) {
      var tz = offsetHours(p.tz, y, m, d), r = E.compute(y, m, d, p.lat, p.lon, tz, { method: CFG.method || 'isna', asr: 'standard', hl: CFG.hl });
      if (CFG.dualAsr) r.asrh = E.compute(y, m, d, p.lat, p.lon, tz, { method: CFG.method || 'isna', asr: 'hanafi', hl: CFG.hl }).asr;
      var wd = new Date(Date.UTC(y, m - 1, d, 12)).getUTCDay();
      h += '<tr' + (wd === 5 ? ' class="is-fri"' : '') + '><th scope="row">' + d + ' ' + ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][wd] + '</th>' + PRAYERS.map(function (x) {
        var min = Math.round(r[x[0]] * 60); min = ((min % 1440) + 1440) % 1440; var hh = Math.floor(min / 60), mi = min % 60;
        return '<td>' + ((hh + 11) % 12 + 1) + ':' + (mi < 10 ? '0' : '') + mi + ' ' + (hh < 12 ? 'AM' : 'PM') + '</td>';
      }).join('') + '</tr>';
    }
    return h + '</tbody></table>';
  }
  function refreshStatic() {
    var a = $('pt-st-a'), b = $('pt-st-b'); if (!FORCE || !a || !b) return;
    var p = byId[FORCE], t = placeToday(p.tz), cur = t.y + '-' + t.m;
    if (a.getAttribute('data-ym') === cur) return;
    var nx = addDays({ y: t.y, m: t.m, d: 1 }, daysIn(t.y, t.m));
    [[a, t.y, t.m], [b, nx.y, nx.m]].forEach(function (x) {
      x[0].innerHTML = staticMonth(p, x[1], x[2]); x[0].setAttribute('data-ym', x[1] + '-' + x[2]);
      var title = $(x[0].id + '-title'); if (title) title.textContent = p.name + ' prayer times, ' + new Date(Date.UTC(x[1], x[2] - 1, 1, 12)).toLocaleDateString('en-US', { month: 'long', year: 'numeric', timeZone: 'UTC' });
    });
  }

  /* ---------- search combobox ---------- */
  var input = $('pt-input'), list = $('pt-list'), active = -1, shown = [];
  function norm(s) { return s.toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function search(q) {
    q = norm(q); if (!q) return CITIES.slice(0, 0);
    var res = [];
    CITIES.forEach(function (c) {
      var n = norm(c[1]), st = c[2].toLowerCase(), sn = norm(STATES[c[2]] || ''), full = n + ' ' + st, full2 = n + ' ' + sn, score = -1;
      if (n === q) score = 0; else if (n.indexOf(q) === 0) score = 1; else if (full.indexOf(q) === 0 || full2.indexOf(q) === 0) score = 2;
      else if (n.split(' ').some(function (w) { return w.indexOf(q) === 0; })) score = 3; else if (sn.indexOf(q) === 0 || st === q) score = 4;
      if (score >= 0) res.push([score, c]);
    });
    res.sort(function (a, b) { return a[0] - b[0] || a[1][1].localeCompare(b[1][1]); });
    return res.slice(0, 8).map(function (r) { return r[1]; });
  }
  function openList() {
    shown = search(input.value); active = shown.length ? 0 : -1;
    if (!input.value.trim()) { list.hidden = true; input.setAttribute('aria-expanded', 'false'); return; }
    list.innerHTML = shown.length ? shown.map(function (c, i) {
      return '<li class="pt-opt" role="option" id="pt-o' + i + '" data-id="' + c[0] + '" aria-selected="' + (i === 0) + '">' + esc(c[1]) + '<small>' + esc(STATES[c[2]] || c[2]) + '</small></li>';
    }).join('') : '<li class="pt-empty" role="presentation">No match yet. Try a larger city nearby, or use your location.</li>';
    list.hidden = false; input.setAttribute('aria-expanded', 'true');
    input.setAttribute('aria-activedescendant', active >= 0 ? 'pt-o0' : '');
  }
  function closeList() { list.hidden = true; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); }
  function pick(id) { setCity(id); closeList(); input.blur(); }
  function setActive(i) {
    var opts = list.querySelectorAll('.pt-opt'); if (!opts.length) return;
    active = (i + opts.length) % opts.length;
    opts.forEach(function (o, j) { o.setAttribute('aria-selected', j === active ? 'true' : 'false'); });
    input.setAttribute('aria-activedescendant', 'pt-o' + active); opts[active].scrollIntoView({ block: 'nearest' });
  }
  input.addEventListener('input', function () { $('pt-clear').classList.toggle('show', !!input.value); openList(); });
  input.addEventListener('focus', function () { input.select(); });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); if (list.hidden) openList(); else setActive(active + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(active - 1); }
    else if (e.key === 'Enter') { e.preventDefault(); if (!list.hidden && shown[active]) pick(shown[active][0]); }
    else if (e.key === 'Escape') { closeList(); }
  });
  list.addEventListener('mousedown', function (e) { var o = e.target.closest('.pt-opt'); if (o) { e.preventDefault(); pick(o.dataset.id); } });
  document.addEventListener('click', function (e) { if (!e.target.closest('.pt-find')) { closeList(); if (state.place) render(); } });
  $('pt-clear').addEventListener('click', function () { input.value = ''; $('pt-clear').classList.remove('show'); input.focus(); closeList(); });

  /* ---------- build static bits ---------- */
  $('pt-chips').innerHTML = CHIPS.map(function (id) { return '<li><button type="button" class="pt-chip" data-id="' + id + '" aria-pressed="false">' + esc(byId[id].name) + '</button></li>'; }).join('');
  $('pt-chips').addEventListener('click', function (e) { var b = e.target.closest('.pt-chip'); if (b) setCity(b.dataset.id); });
  var ms = ''; Object.keys(E.METHODS).forEach(function (k) {
    var m = E.METHODS[k]; ms += '<option value="' + k + '">' + esc(m.name) + ' (' + m.fajr + '° / ' + (m.ishaMinutes ? m.ishaMinutes + ' min' : m.isha + '°') + ')</option>';
  });
  $('pt-method').innerHTML = ms;
  $('pt-adj').innerHTML = PRAYERS.map(function (x) {
    return '<div><label for="pt-adj-' + x[0] + '">' + x[1] + '</label><input class="pt-num" id="pt-adj-' + x[0] + '" type="number" inputmode="numeric" min="-30" max="30" step="1" value="0"></div>';
  }).join('');

  /* ---------- actions ---------- */
  function setCity(id) {
    if (!byId[id]) return;
    if (FORCE && id !== FORCE && PAGES[id]) { location.href = PAGES[id]; return; }
    state.place = byId[id]; state.dayShift = 0; $('pt-msg').textContent = ''; $('pt-msg').className = 'pt-msg';
    save(); setUrl(); render(); startTimer();
  }
  function setUrl() {
    if (FORCE) return;
    try { var u = new URL(location.href); if (state.place && state.place.id) u.searchParams.set('city', state.place.id); else u.searchParams.delete('city'); history.replaceState(null, '', u); } catch (e) {}
  }
  $('pt-locate').addEventListener('click', function () {
    var msg = $('pt-msg'); msg.className = 'pt-msg';
    if (!navigator.geolocation) { msg.textContent = 'This browser cannot share a location. Search for your city instead.'; msg.classList.add('err'); return; }
    msg.textContent = 'Finding your location…';
    navigator.geolocation.getCurrentPosition(function (pos) {
      var tz = CFG.tz || 'America/New_York'; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || tz; } catch (e) {}
      state.place = geoPlace(pos.coords.latitude, pos.coords.longitude, tz); state.dayShift = 0;
      msg.textContent = 'Using your device location. It stays in your browser.'; save(); setUrl(); render(); startTimer();
    }, function (err) {
      msg.textContent = err && err.code === 1 ? 'Location is blocked. Allow it in your browser, or search for your city.' : 'Could not get your location. Search for your city instead.';
      msg.classList.add('err');
    }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 });
  });
  $('pt-prev').addEventListener('click', function () { state.dayShift--; render(); });
  $('pt-nextday').addEventListener('click', function () { state.dayShift++; render(); });
  $('pt-today').addEventListener('click', function () { state.dayShift = 0; render(); });
  $('pt-method').addEventListener('change', function (e) { state.method = e.target.value; save(); render(); });
  if (CFG.dualAsr) { var af = $('pt-asr').closest('.pt-field'); if (af) af.hidden = true; }
  $('pt-hl').addEventListener('change', function (e) { state.hl = e.target.value; save(); render(); });
  $('pt-asr').addEventListener('change', function (e) { state.asr = e.target.value; save(); render(); });
  $('pt-h12').addEventListener('click', function () { state.h12 = true; save(); render(); });
  $('pt-h24').addEventListener('click', function () { state.h12 = false; save(); render(); });
  PRAYERS.forEach(function (x) {
    $('pt-adj-' + x[0]).addEventListener('change', function (e) {
      var v = parseInt(e.target.value, 10); state.adj[x[0]] = isFinite(v) ? Math.max(-30, Math.min(30, v)) : 0; save(); render();
    });
  });
  $('pt-reset').addEventListener('click', function () { for (var k in state.adj) state.adj[k] = 0; state.method = CFG.method || 'isna'; state.asr = 'standard'; state.hl = CFG.hl || 'angle'; save(); render(); });
  $('pt-month').addEventListener('toggle', function () { if ($('pt-month').open) renderMonth(); });
  $('pt-print-btn').addEventListener('click', printMonth);

  /* ---------- start ---------- */
  load();
  var qs = ''; try { qs = new URL(location.href).searchParams.get('city'); } catch (e) {}
  if (qs && byId[qs]) state.place = byId[qs];
  if (FORCE) state.place = byId[FORCE];
  if (!state.place) {
    var tz = ''; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (e) {}
    state.place = byId[CFG.defaultCity || TZ_DEFAULT[tz] || 'new-york-ny'];
  }
  refreshStatic();
  root.classList.add('ready'); var ns = $('pt-noscript'); if (ns) ns.hidden = true;
  render(); startTimer();
})();

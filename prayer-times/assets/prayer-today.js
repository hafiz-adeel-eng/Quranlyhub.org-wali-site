/* Keeps the "today" tables on the per-prayer pages current. The HTML ships with the build date's times (crawlable);
   this script recalculates every row for today's date in the row's own time zone, with the same engine as the tool.
   Row attributes: data-lat, data-lon, data-tz, data-method. Cell attribute: data-k = fajr|sunrise|dhuhr|asr|asrh|maghrib|isha|gap|isha-fajr. */
(function () {
  'use strict';
  var E = window.PrayerEngine; if (!E) return;
  var rows = document.querySelectorAll('tr[data-lat]'); if (!rows.length) return;
  function parts(tz, ms) {
    var o = {}; new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' })
      .formatToParts(new Date(ms)).forEach(function (p) { if (p.type !== 'literal') o[p.type] = parseInt(p.value, 10); });
    return o;
  }
  function offset(tz, y, m, d) { var i = Date.UTC(y, m - 1, d, 12), p = parts(tz, i); return (Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - i) / 36e5; }
  function fmt(h) { var m = Math.round(h * 60); m = ((m % 1440) + 1440) % 1440; var hh = Math.floor(m / 60), mm = m % 60; return ((hh + 11) % 12 + 1) + ':' + (mm < 10 ? '0' : '') + mm + ' ' + (hh < 12 ? 'AM' : 'PM'); }
  function dur(h) { var m = Math.round(h * 60); return Math.floor(m / 60) + ' h ' + (m % 60 < 10 ? '0' : '') + (m % 60) + ' min'; }
  var label = null;
  rows.forEach(function (tr) {
    var lat = +tr.dataset.lat, lon = +tr.dataset.lon, tz = tr.dataset.tz, method = tr.dataset.method, hl = tr.dataset.hl || 'angle';
    var p = parts(tz, Date.now()), tzo = offset(tz, p.year, p.month, p.day);
    var r = E.compute(p.year, p.month, p.day, lat, lon, tzo, { method: method, asr: 'standard', hl: hl });
    r.asrh = E.compute(p.year, p.month, p.day, lat, lon, tzo, { method: method, asr: 'hanafi', hl: hl }).asr;
    r.gap = (r.isha - r.maghrib + 24) % 24; r['isha-fajr'] = (r.fajr - r.isha + 24) % 24;
    tr.querySelectorAll('td[data-k]').forEach(function (td) { var k = td.dataset.k; td.textContent = (k === 'gap' || k === 'isha-fajr') ? dur(r[k]) : fmt(r[k]); });
    if (!label) label = new Date(Date.UTC(p.year, p.month - 1, p.day, 12)).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  });
  document.querySelectorAll('[data-today-label]').forEach(function (el) { if (label) el.textContent = label; });
})();

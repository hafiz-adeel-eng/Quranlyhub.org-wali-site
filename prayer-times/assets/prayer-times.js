/* Prayer time engine. Plain astronomy, runs in the browser and in Node (tests).
   Sun position: low-precision solar coordinates (good to well under a minute for prayer use).
   Event times: hour angle of the sun for a given altitude, iterated twice. */
(function (root) {
  var D2R = Math.PI / 180, R2D = 180 / Math.PI;
  var sin = function (d) { return Math.sin(d * D2R); }, cos = function (d) { return Math.cos(d * D2R); };
  var tan = function (d) { return Math.tan(d * D2R); };
  var asin = function (x) { return Math.asin(x) * R2D; }, acos = function (x) { return Math.acos(x) * R2D; };
  var atan2 = function (y, x) { return Math.atan2(y, x) * R2D; }, acot = function (x) { return Math.atan(1 / x) * R2D; };
  var fix = function (a, b) { a = a - b * Math.floor(a / b); return a < 0 ? a + b : a; };

  var METHODS = {
    isna:  { name: 'ISNA (North America)',            fajr: 15,   isha: 15 },
    mwl:   { name: 'Muslim World League',              fajr: 18,   isha: 17 },
    egypt: { name: 'Egyptian General Authority',       fajr: 19.5, isha: 17.5 },
    karachi: { name: 'University of Islamic Sciences, Karachi', fajr: 18, isha: 18 },
    makkah: { name: 'Umm al-Qura, Makkah',             fajr: 18.5, ishaMinutes: 90 }
  };

  function julian(y, m, d) {
    if (m <= 2) { y -= 1; m += 12; }
    var A = Math.floor(y / 100), B = 2 - A + Math.floor(A / 4);
    return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + d + B - 1524.5;
  }
  function sunPosition(jd) {
    var D = jd - 2451545.0;
    var g = fix(357.529 + 0.98560028 * D, 360);
    var q = fix(280.459 + 0.98564736 * D, 360);
    var L = fix(q + 1.915 * sin(g) + 0.020 * sin(2 * g), 360);
    var e = 23.439 - 0.00000036 * D;
    var RA = fix(atan2(cos(e) * sin(L), cos(L)), 360) / 15;
    var eqt = fix(q / 15 - RA + 12, 24) - 12;
    return { decl: asin(sin(e) * sin(L)), eqt: eqt };
  }

  /* y, m (1-12), d: the calendar date at the place. tz: UTC offset in hours on that date (DST included).
     opts: { method, asr: 'standard'|'hanafi', hl: 'angle'|'seventh' } . Returns hours after local midnight, or NaN. */
  function compute(y, m, d, lat, lon, tz, opts) {
    var meth = METHODS[opts.method] || METHODS.isna;
    var jd = julian(y, m, d) - lon / (15 * 24);
    var noonAt = function (t) { return fix(12 - sunPosition(jd + t / 24).eqt, 24); };
    var angleTime = function (angle, t, ccw) {
      var p = sunPosition(jd + t / 24);
      var a = (-sin(angle) - sin(p.decl) * sin(lat)) / (cos(p.decl) * cos(lat));
      if (a < -1 || a > 1) return NaN;
      return noonAt(t) + (ccw ? -1 : 1) * acos(a) / 15;
    };
    var asrTime = function (factor, t) {
      var p = sunPosition(jd + t / 24);
      return angleTime(-acot(factor + tan(Math.abs(lat - p.decl))), t, false);
    };
    var t = { fajr: 5, sunrise: 6, dhuhr: 12, asr: 13, sunset: 18, isha: 18 };
    for (var i = 0; i < 2; i++) {
      t = {
        fajr: angleTime(meth.fajr, t.fajr || 5, true),
        sunrise: angleTime(0.833, t.sunrise || 6, true),
        dhuhr: noonAt(t.dhuhr),
        asr: asrTime(opts.asr === 'hanafi' ? 2 : 1, t.asr || 13),
        sunset: angleTime(0.833, t.sunset || 18, false),
        isha: meth.ishaMinutes ? NaN : angleTime(meth.isha, t.isha || 18, false)
      };
    }
    var shift = tz - lon / 15;
    var out = {};
    for (var k in t) out[k] = t[k] + shift;
    /* High latitudes: if twilight never reaches the angle, or Fajr/Isha fall outside the night
       fraction, use a share of the night: angle/60 (angle-based, default) or 1/7 of the night. */
    var night = fix(out.sunrise - out.sunset, 24);
    var share = function (angle) { return opts.hl === 'seventh' ? 1 / 7 : angle / 60; };
    if (meth.ishaMinutes) {
      out.isha = out.sunset + meth.ishaMinutes / 60;
    } else {
      var ip = share(meth.isha) * night;
      if (isNaN(out.isha) || fix(out.isha - out.sunset, 24) > ip) out.isha = out.sunset + ip;
    }
    var fp = share(meth.fajr) * night;
    if (isNaN(out.fajr) || fix(out.sunrise - out.fajr, 24) > fp) out.fajr = out.sunrise - fp;
    out.maghrib = out.sunset;
    return out;
  }

  var api = { METHODS: METHODS, compute: compute, julian: julian, sunPosition: sunPosition };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.PrayerEngine = api;
})(typeof window !== 'undefined' ? window : this);

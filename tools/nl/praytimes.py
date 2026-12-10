"""Prayer time calculation (PrayTimes.org algorithm, angle-based high-latitude rule).
Same maths as site/nl/gebedstijden.js so static tables and the live tool agree."""
import math, datetime as dt
from zoneinfo import ZoneInfo
TZ = ZoneInfo('Europe/Amsterdam')
METHODS = {  # key: (label, fajr angle, isha angle)
    'mwl': ('18° / 17° (MWL, zelfde hoeken als Diyanet)', 18.0, 17.0),
    'isna': ('15° / 15° (ISNA)', 15.0, 15.0),
    'uoif': ('12° / 12° (UOIF, veel Europese moskeeën)', 12.0, 12.0),
}
D2R = math.pi / 180
def _fix(a, b): a = a - b * math.floor(a / b); return a + b if a < 0 else a
def _sun(jd):
    d = jd - 2451545.0
    g = _fix(357.529 + 0.98560028 * d, 360); q = _fix(280.459 + 0.98564736 * d, 360)
    L = _fix(q + 1.915 * math.sin(g * D2R) + 0.020 * math.sin(2 * g * D2R), 360)
    e = 23.439 - 0.00000036 * d
    RA = math.atan2(math.cos(e * D2R) * math.sin(L * D2R), math.cos(L * D2R)) / D2R / 15
    eqt = q / 15 - _fix(RA, 24)
    decl = math.asin(math.sin(e * D2R) * math.sin(L * D2R)) / D2R
    return decl, eqt
def _jd(y, m, d):
    if m <= 2: y -= 1; m += 12
    A = y // 100; B = 2 - A + A // 4
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + B - 1524.5
def raw_times(date, lat, lon, fajr_a=18.0, isha_a=17.0, asr_f=1):
    """Returns dict of UTC decimal hours (None if the sun never reaches the angle)."""
    jd0 = _jd(date.year, date.month, date.day) - lon / (15 * 24)
    def mid(t):
        _, eqt = _sun(jd0 + t); return _fix(12 - eqt, 24)
    def ang(angle, t, ccw):
        decl, _ = _sun(jd0 + t); noon = mid(t)
        x = (-math.sin(angle * D2R) - math.sin(decl * D2R) * math.sin(lat * D2R)) / (math.cos(decl * D2R) * math.cos(lat * D2R))
        if abs(x) > 1: return None
        T = math.acos(x) / D2R / 15
        return noon - T if ccw else noon + T
    def asr(f, t):
        decl, _ = _sun(jd0 + t)
        a = -math.atan(1 / (f + math.tan(abs(lat - decl) * D2R))) / D2R
        return ang(a, t, False)
    t = dict(fajr=5, sunrise=6, dhuhr=12, asr=13, sunset=18, isha=18)
    for _ in range(1):
        p = {k: v / 24 for k, v in t.items()}
        t = dict(fajr=ang(fajr_a, p['fajr'], True), sunrise=ang(0.833, p['sunrise'], True), dhuhr=mid(p['dhuhr']),
                 asr=asr(asr_f, p['asr']), sunset=ang(0.833, p['sunset'], False), isha=ang(isha_a, p['isha'], False))
    raw = dict(t)
    night = _fix(t['sunrise'] - t['sunset'], 24)
    def adj(key, base, a, ccw):
        portion = a / 60 * night
        v = t[key]
        diff = None if v is None else (_fix(base - v, 24) if ccw else _fix(v - base, 24))
        if v is None or diff > portion:
            t[key] = base - portion if ccw else base + portion
            return True
        return False
    fa = adj('fajr', t['sunrise'], fajr_a, True)
    ia = adj('isha', t['sunset'], isha_a, False)
    out = {k: v - lon / 15 for k, v in t.items()}
    out['maghrib'] = out['sunset']
    out['_fajr_adjusted'] = fa; out['_isha_adjusted'] = ia
    out['_fajr_none'] = raw['fajr'] is None; out['_isha_none'] = raw['isha'] is None
    return out
def to_local(date, h):
    base = dt.datetime(date.year, date.month, date.day, tzinfo=dt.timezone.utc)
    return (base + dt.timedelta(minutes=round(h * 60))).astimezone(TZ)
def times(date, lat, lon, method='mwl', asr_f=1):
    _, fa, ia = METHODS[method]
    r = raw_times(date, lat, lon, fa, ia, asr_f)
    keys = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha']
    res = {k: to_local(date, r[k]) for k in keys}
    res.update({k: r[k] for k in r if k.startswith('_')})
    return res
def hm(t): return t.strftime('%H:%M')

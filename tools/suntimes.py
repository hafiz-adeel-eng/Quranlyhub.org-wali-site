"""Approximate sunrise/sunset (NOAA algorithm) for the city pages. Rounded to the minute; use 'about' in copy."""
import math, datetime as dt, json
CITIES = {  # name: (lat, lon, utc offset Dec 21 2026, utc offset Jun 21 2027)
 'toronto':(43.65,-79.38,-5,-4),'scarborough':(43.77,-79.26,-5,-4),'mississauga':(43.59,-79.64,-5,-4),
 'brampton':(43.73,-79.76,-5,-4),'ottawa':(45.42,-75.70,-5,-4),'london':(42.98,-81.25,-5,-4),
 'windsor':(42.32,-83.04,-5,-4),'kitchener-waterloo':(43.45,-80.49,-5,-4),'montreal':(45.50,-73.57,-5,-4),
 'calgary':(51.05,-114.07,-6,-6),'edmonton':(53.55,-113.49,-6,-6),'vancouver':(49.28,-123.12,-7,-7),
 'surrey':(49.19,-122.85,-7,-7),'halifax':(44.65,-63.57,-4,-3),'winnipeg':(49.90,-97.14,-5,-5)}
def sun(lat, lon, date, off, rise):
    n = date.timetuple().tm_yday
    g = 2*math.pi/365*(n-1)
    eqt = 229.18*(0.000075+0.001868*math.cos(g)-0.032077*math.sin(g)-0.014615*math.cos(2*g)-0.040849*math.sin(2*g))
    decl = 0.006918-0.399912*math.cos(g)+0.070257*math.sin(g)-0.006758*math.cos(2*g)+0.000907*math.sin(2*g)-0.002697*math.cos(3*g)+0.00148*math.sin(3*g)
    la = math.radians(lat)
    ha = math.degrees(math.acos(math.cos(math.radians(90.833))/(math.cos(la)*math.cos(decl))-math.tan(la)*math.tan(decl)))
    m = 720-4*(lon+(ha if rise else -ha))-eqt   # minutes UTC
    m += off*60
    return int(round(m))
def fmt(m): h,mm=divmod(m,60); return f"{(h-1)%12+1}:{mm:02d} {'am' if h<12 else 'pm'}"
out={}
for c,(la,lo,o1,o2) in CITIES.items():
    d1=dt.date(2026,12,21); d2=dt.date(2027,6,21)
    out[c]=dict(dec_rise=fmt(sun(la,lo,d1,o1,True)),dec_set=fmt(sun(la,lo,d1,o1,False)),jun_rise=fmt(sun(la,lo,d2,o2,True)),jun_set=fmt(sun(la,lo,d2,o2,False)),
                pk_dec=5-o1,pk_jun=5-o2)
if __name__=='__main__':
    for c,v in out.items():print(c.ljust(20),v)

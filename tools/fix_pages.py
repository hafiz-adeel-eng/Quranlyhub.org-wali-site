"""Fixes on non-city pages: placeholders, stale time-zone tables, long titles, long description.
python3 -I tools/fix_pages.py <src_pages_dir> <out_dir>   (src files named like the fetched pages, e.g. female-quran-teacher-canada.html, courses__noorani-qaida.html)"""
import sys,re,os,html
SRC,OUT=sys.argv[1],sys.argv[2]
TITLES={
 'about-us':'About QuranlyHub | Online Quran Academy in Canada',
 'contact':'Contact QuranlyHub | Book a Free Quran Trial Class',
 'courses__noorani-qaida':'Noorani Qaida Online in Canada | QuranlyHub',
 'courses__quran-memorization-hifz':'Online Hifz Course in Canada | QuranlyHub',
 'courses__quranic-arabic':'Quranic Arabic Online in Canada | QuranlyHub',
 'free-resources__free-hifz-classes':'Free Online Hifz Classes in Canada | QuranlyHub',
 'free-resources__hifz-for-adults':'Hifz Classes for Adults in Canada | QuranlyHub',
 'free-trial':'Free Quran Trial Class in Canada | QuranlyHub',
 'home':'Quran Classes Near Me in Canada | QuranlyHub',
 'pricing':'Quran Classes Price in Canada | QuranlyHub',
 'online-quran-classes-ontario':'Online Quran Classes in Ontario | QuranlyHub',
}
def path_of(name):
    if name=='home':return 'index.html'
    return name.replace('__','/')+'/index.html'
def rep(s,a,b,name):
    assert a in s,(name,a[:60]);return s.replace(a,b)
def fix_title(s,name):
    old=html.unescape(re.search(r'<title>(.*?)</title>',s,re.S).group(1)).strip();new=TITLES[name]
    assert len(new)<=60
    return s.replace(html.escape(old,quote=False),new).replace(old,new),old
wa_icon=None
for f in os.listdir(SRC):
    pass
home=open(f'{SRC}/home.html',encoding='utf8').read()
wa_href=re.search(r'href="(https://wa\.me/923439486140\?text=[^"]+)"',home).group(1)
wa_icon=re.search(r'(<svg class="icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17\.472.*?</svg>)',home,re.S).group(1)
def tz_fix(s,name):
    for lab,newlab,gap_old,gap_new in [('Central \\(CT\\)','Manitoba (MBT)','11 hours in winter, 10 in summer','10 hours, all year'),
                                      ('Mountain \\(MT\\)','Alberta (ABT)','12 hours in winter, 11 in summer','11 hours, all year'),
                                      ('Pacific \\(PT\\)','Pacific (PT)','13 hours in winter, 12 in summer','12 hours, all year')]:
        pat=re.compile(r'<td>'+lab+r'</td>(<td>.*?</td>)<td>'+re.escape(gap_old)+'</td>',re.S)
        assert pat.search(s),(name,lab)
        s=pat.sub(lambda m:'<td>'+newlab+'</td>'+m.group(1)+'<td>'+gap_new+'</td>',s,count=1)
    return s
DST_HOME=("Most of Canada changes its clocks on the second Sunday in March and the first Sunday in November. Saskatchewan does not change its clocks. Pakistan does not observe daylight saving at all, so the gap shifts by an hour when your clocks change.",
 "Ontario, Quebec and Nova Scotia still change their clocks on the second Sunday in March and the first Sunday in November. British Columbia (since March 2026), Alberta and Manitoba (both since 1 November 2026) have stopped changing clocks, and Saskatchewan never did. Pakistan does not observe daylight saving at all, so the gap to Pakistan shifts by an hour only where clocks still change.")
made=[]
def write(name,s):
    p=f'{OUT}/{path_of(name)}';os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf8').write(s);made.append(name)
for name in TITLES:
    s=open(f'{SRC}/{name}.html',encoding='utf8').read()
    if name=='home':
        s=tz_fix(s,name)
        s=rep(s,*DST_HOME,name)
    s,old=fix_title(s,name);write(name,s)
# female teacher page
name='female-quran-teacher-canada';s=open(f'{SRC}/{name}.html',encoding='utf8').read()
s=rep(s,'href="{WA}"',f'href="{wa_href}"',name);s=rep(s,'{WA_ICON}',wa_icon,name)
s=rep(s,'<td><a href="/online-quran-classes-st-johns/">St. John&rsquo;s</a></td>','<td>St. John&rsquo;s</td>',name)
s=tz_fix(s,name)
s=rep(s,"Most of Canada changes its clocks on the second Sunday in March and the first Sunday in November. Pakistan does not observe daylight saving at all, so the gap shifts by an hour when your clocks change.",
 "Ontario, Quebec and Nova Scotia still change their clocks on the second Sunday in March and the first Sunday in November. British Columbia (since March 2026), Alberta and Manitoba (both since 1 November 2026) have stopped changing clocks. Pakistan does not observe daylight saving at all, so the gap to Pakistan shifts by an hour only where clocks still change.",name)
s=rep(s,"In winter, Toronto is 10 hours behind Pakistan; in summer, 9 hours. The same one-hour shift applies in every zone.","In winter, Toronto is 10 hours behind Pakistan; in summer, 9 hours. The same one-hour shift applies in every zone that still changes its clocks.",name)
s=rep(s,"Saskatchewan is the exception. It does not observe daylight saving, so it stays on Central Standard Time all year. A family in Saskatchewan is always 11 hours behind Pakistan, and in summer sits one hour behind Winnipeg, even though both are in the Central zone. Your slot stays the same in your time. We handle the rest.",
 "Saskatchewan has never changed its clocks and stays on UTC-6 all year. A family in Saskatchewan is always 11 hours behind Pakistan, on the same time as Calgary and Edmonton and one hour behind Winnipeg. Your slot stays the same in your time. We handle the rest.",name)
old_desc=re.search(r'<meta name="description" content="(.*?)">',s).group(1)
new_desc="Looking for a female Quran teacher in Canada? Private online classes for girls and women with qualified female tutors, flexible times and a free trial."
assert len(new_desc)<=160;s=s.replace(old_desc,new_desc)
write(name,s)
# kids page table
name='quran-classes-for-kids';s=open(f'{SRC}/{name}.html',encoding='utf8').read()
s=rep(s,'<td>Central</td><td>Winnipeg, Regina</td><td>4–8 pm</td><td>11 hours in winter, 10 in summer</td>','<td>Manitoba (MBT)</td><td>Winnipeg</td><td>4–8 pm</td><td>10 hours, all year</td></tr><tr><td>Saskatchewan (CST)</td><td>Regina</td><td>4–8 pm</td><td>11 hours, all year</td>',name)
s=rep(s,'<td>Mountain</td><td>Calgary, Edmonton</td><td>4–8 pm</td><td>12 hours in winter, 11 in summer</td>','<td>Alberta (ABT)</td><td>Calgary, Edmonton</td><td>4–8 pm</td><td>11 hours, all year</td>',name)
s=rep(s,'<td>Pacific</td><td>Vancouver</td><td>4–8 pm</td><td>13 hours in winter, 12 in summer</td>','<td>Pacific</td><td>Vancouver</td><td>4–8 pm</td><td>12 hours, all year</td>',name)
s=rep(s,"Pakistan does not change its clocks, and most of Canada does: clocks go forward on the second Sunday in March and back on the first Sunday in November. British Columbia stopped changing its clocks in March 2026 and now stays on UTC−7 all year. Saskatchewan stays on UTC−6 all year.",
 "Pakistan does not change its clocks. Ontario, Quebec and Nova Scotia still do: clocks go forward on the second Sunday in March and back on the first Sunday in November. British Columbia stopped changing its clocks in March 2026 and now stays on UTC−7 all year. Alberta (UTC−6) and Manitoba (UTC−5) stopped on 1 November 2026, and Saskatchewan stays on UTC−6 all year.",name)
write(name,s)
print('written',len(made),made)

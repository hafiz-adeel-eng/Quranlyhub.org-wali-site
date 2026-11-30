"""Site-wide internal link pass + sitemap. Run after build_city_pages, fix_pages, build_hubs.
python3 -I link_pass.py <src_pages_dir> <out_dir> <sitemap_src>"""
import sys,re,os,glob
SRC,OUT,SM=sys.argv[1],sys.argv[2],sys.argv[3]
def out_path(name):
    return f'{OUT}/index.html' if name=='home' else f'{OUT}/'+name.replace('__','/')+'/index.html'
FOOT_OLD='<a href="/quran-classes-for-new-muslims/">Quran Classes for New Muslims</a>'
FOOT_NEW=FOOT_OLD+'\n      <a href="/online-quran-classes-canada/">Quran Classes by City</a>'
n=0
for f in sorted(glob.glob(f'{SRC}/*.html')):
    name=os.path.basename(f)[:-5]
    p=out_path(name)
    s=open(p if os.path.exists(p) else f,encoding='utf8').read()
    if '/online-quran-classes-canada/">Quran Classes by City' not in s:
        assert FOOT_OLD in s,name
        s=s.replace(FOOT_OLD,FOOT_NEW,1)
    if name=='home':
        L=lambda slug,t:f'<a href="/online-quran-classes-{slug}/">{t}</a>'
        for a,b in [('<td>Halifax, Moncton, Charlottetown</td>',f"<td>{L('halifax','Halifax')}, Moncton, Charlottetown</td>"),
                    ('<td>Toronto, Mississauga, Ottawa, Montreal</td>',f"<td>{L('toronto','Toronto')}, {L('mississauga','Mississauga')}, {L('ottawa','Ottawa')}, {L('montreal','Montreal')}</td>"),
                    ('<td>Winnipeg</td>',f"<td>{L('winnipeg','Winnipeg')}</td>"),
                    ('<td>Calgary, Edmonton</td>',f"<td>{L('calgary','Calgary')}, {L('edmonton','Edmonton')}</td>"),
                    ('<td>Vancouver, Surrey</td>',f"<td>{L('vancouver','Vancouver')}, {L('surrey','Surrey')}</td>")]:
            if b not in s:
                assert a in s,(a);s=s.replace(a,b,1)
        add=('<p>Find your city: see <a href="/online-quran-classes-canada/">Quran classes across Canada</a>, or go straight to '
             '<a href="/online-quran-classes-ontario/">Ontario</a>, <a href="/online-quran-classes-alberta/">Alberta</a> or '
             '<a href="/online-quran-classes-british-columbia/">British Columbia</a>.</p>')
        if add not in s:
            i=s.find('Your slot stays the same in your time. We handle the rest.</p>');assert i>0
            j=i+len('Your slot stays the same in your time. We handle the rest.</p>')
            s=s[:j]+'\n      '+add+s[j:]
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf8').write(s);n+=1
print('pages written',n)
# sitemap
sm=open(SM,encoding='utf8').read()
new=['canada','alberta','british-columbia']
if 'online-quran-classes-canada' not in sm:
    ent=''.join(f'  <url><loc>https://quranlyhub.org/online-quran-classes-{x}/</loc><lastmod>2026-11-30</lastmod></url>\n' for x in new)
    sm=sm.replace('</urlset>',ent+'</urlset>')
sm=re.sub(r'(<loc>https://quranlyhub\.org/online-quran-classes-[a-z-]+/</loc>\s*<lastmod>)[^<]*',r'\g<1>2026-11-30',sm)
open(f'{OUT}/sitemap.xml','w',encoding='utf8').write(sm);print('sitemap urls',sm.count('<loc>'))

import glob,sys,os
MENU='''
      <div class="nav-item">
        <button class="nav-drop-toggle" type="button" aria-expanded="false" aria-haspopup="true">Prayer Times <svg class="chev" viewBox="0 0 12 8" fill="none" aria-hidden="true"><path d="M1 1.5L6 6.5L11 1.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        <div class="nav-drop">
          <a href="/nl/gebedstijden/" hreflang="nl">Gebedstijden Nederland</a>
          <a href="/nl/gebedstijden/amsterdam/" hreflang="nl">Amsterdam</a>
          <a href="/nl/gebedstijden/rotterdam/" hreflang="nl">Rotterdam</a>
          <a href="/nl/gebedstijden/den-haag/" hreflang="nl">Den Haag</a>
          <a href="/nl/gebedstijden/utrecht/" hreflang="nl">Utrecht</a>
          <a href="/nl/ramadan/" hreflang="nl">Ramadan 2027</a>
          <a href="/nl/suikerfeest/" hreflang="nl">Suikerfeest 2027</a>
        </div>
      </div>'''
root=sys.argv[1]; n=0; skipped=[]
for p in glob.glob(os.path.join(root,'**','*.html'),recursive=True):
    if '/nl/' in p: continue
    h=open(p,encoding='utf-8').read()
    if 'class="site-nav"' not in h: continue
    if '>Prayer Times <svg' in h: continue
    i=h.find('>Locations <svg')
    if i<0: skipped.append(p); continue
    end=h.find('</div>\n      </div>',i)
    nav_end=h.find('</nav>',i)
    if end<0 or end>nav_end: skipped.append(p); continue
    end+=len('</div>\n      </div>')
    h=h[:end]+MENU+h[end:]; open(p,'w',encoding='utf-8').write(h); n+=1
print('updated',n,'skipped',skipped)

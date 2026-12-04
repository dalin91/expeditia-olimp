import sys, os, re, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
import data_a, data_b, data_c
from meta import M, GRID_HINTS, BOSSES
from twins import T as TW, TWMAP
from controls import C as CTRL

def esc(t): return t.replace('&','&amp;')
def find_brace(s,i):
    # s[i]=='{' ; return index of matching '}'
    d=0
    for j in range(i,len(s)):
        if s[j]=='{': d+=1
        elif s[j]=='}':
            d-=1
            if d==0: return j
    raise ValueError('unbalanced: '+s[i:i+60])
MATH=[]
def protect(s):
    out=''; i=0
    while i<len(s):
        if s.startswith(r'\[',i):
            j=s.index(r'\]',i); MATH.append((s[i+2:j],True)); out+='\x00%d\x00'%(len(MATH)-1); i=j+2
        elif s[i]=='$':
            j=s.index('$',i+1); MATH.append((s[i+1:j],False)); out+='\x00%d\x00'%(len(MATH)-1); i=j+1
        else: out+=s[i]; i+=1
    return out
def macros(s):
    for cmd,tag in [('textbf','b'),('textit','i'),('emph','i')]:
        while '\\'+cmd+'{' in s:
            i=s.index('\\'+cmd+'{'); b=i+len(cmd)+1; j=find_brace(s,b)
            s=s[:i]+'<%s>'%tag+s[b+1:j]+'</%s>'%tag+s[j+1:]
    return s
def lists(s):
    s=re.sub(r'\\begin\{enumerate\}\[[^\]]*\]','<ol class="ab">',s)
    s=s.replace(r'\begin{enumerate}','<ol class="ab">').replace(r'\end{enumerate}','</li></ol>')
    s=s.replace(r'\begin{itemize}','<ul>').replace(r'\end{itemize}','</li></ul>')
    # first \item after list open must not close a li
    s=re.sub(r'(<ol class="ab">|<ul>)\s*\\item\s*',r'\1<li>',s)
    s=re.sub(r'\s*\\item\s*','</li><li>',s)
    return s
def tex2html(s, nl_br=False):
    s=protect(s)
    s=esc(s)
    s=macros(s)
    s=lists(s)
    s=re.sub(r'\\par\\(medskip|bigskip|smallskip)','<br>',s)
    s=s.replace(r'\dots','…').replace(r'\ldots','…')
    s=s.replace(r'\par','<br>').replace('\\\\','<br>').replace('~','\u00a0').replace(r'\,','\u2009').replace(r'\quad',' ')
    if nl_br: s=s.replace('\n','<br>')
    else: s=s.replace('\n',' ')
    s=re.sub(r'(<br>\s*){2,}','<br>',s).strip()
    s=re.sub(r'^(<br>)+|(<br>)+$','',s)
    def rep(m):
        k=int(m.group(1)); tex,disp=MATH[k]
        t=tex.strip().replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
        return ('<div class="md">%s</div>' if disp else '<span class="m">%s</span>')%t
    s=re.sub('\x00(\\d+)\x00',rep,s)
    if '\\' in re.sub(r'<(span|div) class="m[d]?">.*?</(span|div)>','',s):
        print('WARN leftover backslash:', re.sub(r'<(span|div) class="m[d]?">.*?</(span|div)>','',s)[:200])
    return s
def part(p):
    p=dict(p)
    p['q']=tex2html(p['q'])
    if p['t']=='mc': p['o']=list(p['o'])
    return p


# ---- etapa 2: soluția și geamăna pe fiecare punct (a, b, c) ----
SPL=re.compile(r'(?:(?<=^)|(?<=[\s>(]))([a-e])\)\s')
def unit_of(q):
    m=re.match(r'^([a-e])\)',q.strip()); return m.group(1) if m else None
def units(parts):
    us=[unit_of(p['q']) for p in parts]
    if any(u is None for u in us): return ['*']*len(us)   # fără puncte: toată problema e un singur punct
    return us
def split_sol(sol, us):
    """Împarte soluția (LaTeX) pe puncte. Textul de dinainte de primul 'a)' e comun și se pune la fiecare punct,
    cu excepția cazului în care lipsește chiar 'a)' (atunci textul de început ESTE punctul a)."""
    if sol is None: return None
    want=sorted(set(us))
    if want==['*']: return {'*':sol}
    ms=list(SPL.finditer(sol)); seg={}
    pre=sol[:ms[0].start()].strip() if ms else sol.strip()
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(sol)
        seg.setdefault(m.group(1),[]).append(sol[m.start():e].strip())
    seg={k:'\n'.join(v) for k,v in seg.items()}
    if pre and want[0] not in seg: seg[want[0]]=want[0]+') '+pre; pre=''
    missing=[u for u in want if u not in seg]
    if missing: raise SystemExit('soluția nu are punctele %s: %s'%(missing,sol[:80]))
    return {u:((pre+'\n') if pre else '')+seg[u] for u in want}
def mk_parts(parts, us, src, nr, i):
    """Părțile cu eticheta de punct; demonstrațiile primesc pasul de control (etapa 3)."""
    out=[]; k=0
    for p,u in zip(parts,us):
        d=dict(part(p),u=u)
        if p['t']=='proof':
            d['c']=part(CTRL[(src,nr,i,k)]); k+=1
        out.append(d)
    return out
def twin_map(key, ous, tus):
    oset=sorted(set(ous)); tset=sorted(set(tus))
    if key in TWMAP:
        mp=TWMAP[key]; assert sorted(mp)==oset and all(set(v)<=set(tset) for v in mp.values()), ('TWMAP greșit',key)
        return mp
    if oset==['*'] or tset==['*']: return {u:tset for u in oset}
    bad=[u for u in oset if u not in tset]
    if bad: raise SystemExit('geamăna %s nu are punctele %s; completează TWMAP'%(key,bad))
    return {u:[u] for u in oset}

from hint_units import HU
def unit_hints(key, hints, us):
    """Indiciile pe punct (hint_units.py): (texte, punctul fiecăruia). Problemele cu un singur punct păstrează indiciile din meta.py."""
    order=[]
    for u in us:
        if u not in order: order.append(u)
    if key not in HU:
        assert len(order)==1, ('problema %s are mai multe puncte, dar nu are indicii pe punct în hint_units.py'%(key,))
        return [tex2html(h) for h in hints], [order[0]]*len(hints)
    hu=[u for u,_ in HU[key]]
    assert set(hu)==set(order), ('indiciile pe punct pentru %s: %s, punctele problemei: %s'%(key,sorted(set(hu)),order))
    assert [u for i,u in enumerate(hu) if u not in hu[:i]]==order, ('indiciile pentru %s nu sunt în ordinea punctelor'%(key,))
    return [tex2html(h) for _,h in HU[key]], hu

PLANETS=[(1,'Puteris','Calcul cu puteri'),(2,'Cifronia','Ultima cifră'),(3,'Digitalia','Ecuații cu cifre'),(4,'Restopia','Împărțirea cu rest'),
(5,'Orbis','Cerc, tabele, paritate'),(6,'Quadra','Pătrate și cuburi'),(7,'Mixtar','Antrenament de concurs'),(8,'Sumcifra','Suma cifrelor'),
(9,'Șirion','Șiruri și vârste'),(10,'Metodia','Metode aritmetice'),(11,'Arena','Grile și stil București'),(12,'Divizia','Divizibilitate'),
(13,'Restus','Resturi'),(14,'Fracta','Fracții')]
allf=data_a.FISE_A+data_b.FISE_B+data_c.FISE_C
fise={}
for f in allf:
    if 'simulare' in f: continue
    d=dict(nr=f['nr'],sapt=f['sapt'],tema=f['tema'],sursa=f['sursa'])
    if 'grila' in f:
        d['grid']=[dict(q=tex2html(q),o=[tex2html(x) for x in o],a="ABCDE".index(L),why=tex2html(w),hint=tex2html(h))
                   for (q,o,(L,w)),h in zip(f['grila'],GRID_HINTS[f['nr']])]
    else:
        d['probs']=[]
        for i,(st,sol) in enumerate(zip(f['probleme'],f['solutii']),1):
            hints,parts=M[(f['nr'],i)]
            us=units(parts)
            hh,hu=unit_hints((f['nr'],i),hints,us)
            pr=dict(html=tex2html(st),hints=hh,hu=hu,parts=mk_parts(parts,us,'O',f['nr'],i),sol=tex2html(sol,nl_br=True),
                    sols={u:tex2html(x,nl_br=True) for u,x in split_sol(sol,us).items()})
            if (f['nr'],i) in TW:
                ts,tp,tsol=TW[(f['nr'],i)]; tus=units(tp)
                pr['tw']=dict(html=tex2html(ts),parts=mk_parts(tp,tus,'T',f['nr'],i),sol=tex2html(tsol,nl_br=True),
                              sols={u:tex2html(x,nl_br=True) for u,x in split_sol(tsol,tus).items()},map=twin_map((f['nr'],i),us,tus))
            d['probs'].append(pr)
    fise[f['nr']]=d
planets=[]
for w,name,sub in PLANETS:
    planets.append(dict(w=w,name=name,sub=sub,fise=[f['nr'] for f in allf if f['sapt']==w and 'simulare' not in f]))
NPSOL=[r"a) Numărătorul: $65\cdot 1024 : 2080 = 32$, apoi $32\cdot 2^{24}\cdot 5-2^{29}\cdot 3 = 2^{29}\cdot 5-2^{29}\cdot 3 = 2^{30}$. Numitorul: $2^{20}\cdot 2^{20}:2^{24}\cdot 2^{14} = 2^{30}$. Rezultat: $1$.\nb) $34+6+1 = 41$ de zerouri.",
r"$n = \overline{abc}$, răsturnatul $\overline{cba}$; din câtul 5, $c = 1$. Verificând $a = 5,\dots,9$ și restul prim, mai mic decât împărțitorul: $601, 611, 841, 851$ (ex. $601 = 5\cdot 106+71$). Dacă se acceptă un răsturnat cu zero în față, se adaugă $370$ ($= 5\cdot 73+5$).",
r"Dacă o cifră este $0$, produsul e $0$ și numărul este $2026$, care are toate cifrele pare: convine. Fără cifra $0$, toate cifrele sunt $2, 4, 6$ sau $8$; produsul e cel mult $8^4 = 4096$, deci numărul e cel mult $6122$ și $a\in\{2,4,6\}$. Verificând cazurile, nu apare altă soluție. Răspuns: $2026$.",
r"a) Pornind de la vecinul lui $1$, celelalte 9 numere formează trei triplete vecine disjuncte cu suma $54$; media $18$, deci unul are suma $\ge 18$.\nb) Exemplu: $1, 4, 9, 5, 3, 7, 8, 2, 6, 10$ (pe cerc)."]
bosses=[]
for b in BOSSES:
    bb=dict(id=b['id'],after=b['after'],nr=b['nr'],titlu=b['titlu'],sub=b['sub'],link=b['link'],probs=[])
    for i,(hints,parts) in enumerate(b['meta']):
        us=units(parts)
        hh,hu=unit_hints((b['id'],i+1),hints,us)
        pr=dict(hints=hh,hu=hu,parts=mk_parts(parts,us,'B',b['id'],i+1))
        if b['probleme']:
            sol=NPSOL[i].replace(r'\n','\n'); pr['html']=tex2html(b['probleme'][i]); pr['sol']=tex2html(sol,nl_br=True)
            pr['sols']={u:tex2html(x,nl_br=True) for u,x in split_sol(sol,us).items()}
        else: pr['html']=None; pr['sol']=None; pr['sols']=None
        bb['probs'].append(pr)
    bosses.append(bb)
content=dict(planets=planets,fise=fise,bosses=bosses)
json.dump(content,open('content.latex.json','w',encoding='utf-8'),ensure_ascii=False)
print('fise',len(fise),'bytes',len(json.dumps(content,ensure_ascii=False).encode()))

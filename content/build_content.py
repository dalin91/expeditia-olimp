import sys, os, re, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
import data_a, data_b, data_c
from meta import M, GRID_HINTS, BOSSES
from twins import T as TW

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
            pr=dict(html=tex2html(st),hints=[tex2html(h) for h in hints],parts=[part(p) for p in parts],sol=tex2html(sol,nl_br=True))
            if (f['nr'],i) in TW:
                ts,tp,tsol=TW[(f['nr'],i)]; pr['tw']=dict(html=tex2html(ts),parts=[part(p) for p in tp],sol=tex2html(tsol,nl_br=True))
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
        pr=dict(hints=[tex2html(h) for h in hints],parts=[part(p) for p in parts])
        if b['probleme']: pr['html']=tex2html(b['probleme'][i]); pr['sol']=tex2html(NPSOL[i].replace(r'\n','\n'),nl_br=True)
        else: pr['html']=None; pr['sol']=None
        bb['probs'].append(pr)
    bosses.append(bb)
content=dict(planets=planets,fise=fise,bosses=bosses)
json.dump(content,open('content.latex.json','w',encoding='utf-8'),ensure_ascii=False)
print('fise',len(fise),'bytes',len(json.dumps(content,ensure_ascii=False).encode()))

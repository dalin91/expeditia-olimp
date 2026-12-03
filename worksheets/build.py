import os, subprocess, sys, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content'))

PRE = r"""\documentclass[12pt,a4paper]{article}
\usepackage{amsmath,amssymb}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[a4paper,margin=2cm]{geometry}
\usepackage{enumitem}
\usepackage{tabularx}
\usepackage{fancyhdr}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt}
\pagestyle{fancy}\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyfoot[C]{\small %FOOT%}
\begin{document}
"""
POST = r"\end{document}" + "\n"

def header(f, sol=False):
    kind = "SOLUȚII ȘI BAREM (pentru părinte)" if sol else "Fișă de lucru"
    h = (r"{\large\bfseries Fișa %d \hfill Săptămâna %d}\\[2pt]" % (f['nr'], f['sapt'])
         + r"{\Large\bfseries %s}\\[2pt]" % f['tema']
         + r"{\small %s \quad|\quad Surse suplimentare: %s}\par\medskip" % (kind, f['sursa']))
    if not sol and 'grila' in f:
        h += (r"\begin{tabularx}{\textwidth}{|X|c|}\hline "
              r"Nume: \hspace{4cm} Data: & Răspunsuri corecte \\ \hline "
              r"Timp de lucru: \textbf{60 de minute}. 12 întrebări, 1 punct fiecare. & \phantom{00}/12 \\ \hline"
              r"\end{tabularx}\par\medskip")
        return h
    if not sol and 'simulare' not in f:
        h += (r"\begin{tabularx}{\textwidth}{|X|c|c|c|c|}\hline "
              r"Nume: \hspace{4cm} Data: & P1 & P2 & P3 & Total \\ \hline "
              r"Timp de lucru: \textbf{60 de minute}. Fiecare problemă: 7 puncte. Scrie rezolvarea completă pe foi separate. & \phantom{000} & \phantom{000} & \phantom{000} & \phantom{00}/21 \\ \hline"
              r"\end{tabularx}\par\medskip")
    return h

def doc_enunt(f):
    body = header(f)
    if 'simulare' in f:
        body += f['simulare']
    elif 'grila' in f:
        body += r"\textit{Fiecare întrebare are un singur răspuns corect. Încercuiește litera. Pe ciornă scrie calculul, ca să-l poți verifica la final.}\par\medskip"
        body += r"\begin{enumerate}[leftmargin=*,itemsep=6pt]"
        for q, opts, _ in f['grila']:
            body += r"\item " + q + r"\\[1pt]" + r"\quad ".join(
                r"\textbf{%s)}~%s" % (L, o) for L, o in zip("ABCDE", opts))
        body += r"\end{enumerate}"
    else:
        for i, p in enumerate(f['probleme'], 1):
            body += r"\textbf{Problema %d.} \textit{(7 puncte)}\par " % i + p + r"\par\bigskip"
    return body

def doc_sol(f):
    body = header(f, sol=True)
    if 'grila' in f:
        body += r"\begin{enumerate}[leftmargin=*,itemsep=3pt]"
        for q, opts, (ans, why) in f['grila']:
            body += r"\item \textbf{%s} \quad %s" % (ans, why)
        body += r"\end{enumerate}"
        body += r"\par Punctaj: 1 punct pe întrebare (12 puncte). Peste 9: foarte bine; sub 6: refaceți întrebările greșite."
    else:
        for i, sl in enumerate(f['solutii'], 1):
            lab = "Problema %d" % i if len(f['solutii']) > 1 or 'simulare' not in f else "Răspunsuri"
            body += r"\textbf{%s.}\par " % lab + sl.replace("\n", r"\par ") + r"\par\medskip"
    return body

def compile_tex(name, body, outdir, foot):
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(os.path.dirname(__file__), 'tmp')
    os.makedirs(tmp, exist_ok=True)
    tex = os.path.join(tmp, name + '.tex')
    body = body.replace(r'\begin{enumerate}[a)]', r'\begin{enumerate}[label=\alph*),itemsep=2pt]')
    open(tex, 'w', encoding='utf-8').write(PRE.replace('%FOOT%', foot) + body + POST)
    for _ in range(1):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', name + '.tex'],
                           cwd=tmp, capture_output=True, text=True, errors='replace')
    if r.returncode != 0:
        print(r.stdout[-2500:]); raise SystemExit('latex failed ' + name)
    shutil.copy(os.path.join(tmp, name + '.pdf'), os.path.join(outdir, name + '.pdf'))

def build(fise, outdir):
    for f in fise:
        n = "Fisa_%02d" % f['nr']
        compile_tex(n, doc_enunt(f), outdir, "Pregătire olimpiadă – clasa a V-a")
        compile_tex(n + "_SOLUTII", doc_sol(f), os.path.join(outdir, "Solutii"), "Soluții – nu se dau elevului înainte de rezolvare")
        print('built', n)

if __name__ == '__main__':
    out = sys.argv[1]
    mods = sys.argv[2:]
    for m in mods:
        mod = __import__(m)
        fise = [v for k, v in vars(mod).items() if k.startswith('FISE_')][0]
        build(fise, out)

"""Bloc C: fișele 23-28 (spre etapa pe sectoare)."""

FISE_C = [
dict(nr=23, sapt=12, tema="Criterii de divizibilitate", sursa="L 3.1 (p. 111), E II.4 (p. 77)",
probleme=[
r"""Aflați toate numerele de forma $\overline{7x3y}$ care se divid cu $15$.""",
r"""\begin{enumerate}[a)]
\item Aflați cel mai mic număr de forma $\overline{2026ab}$ care se divide cu $45$.
\item Arătați că orice număr de forma $\overline{abab}$ se divide cu $101$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că, pentru orice număr $\overline{abc}$ cu $c\ne 0$, diferența $\overline{abc}-\overline{cba}$ se divide cu $99$.
\item Aflați numerele $\overline{abc}$ pentru care $\overline{abc}-\overline{cba} = 495$ și $a+b+c = 18$.
\end{enumerate}""",
],
solutii=[
r"""$15 = 3\cdot 5$, deci numărul trebuie să se dividă cu $3$ și cu $5$ \textbf{(1p)}.
Divizibil cu 5: $y\in\{0,5\}$ \textbf{(1p)}. Divizibil cu 3: $10+x+y$ multiplu de 3 \textbf{(1p)}.
$y = 0$: $x\in\{2,5,8\}$; $y = 5$: $x\in\{0,3,6,9\}$ \textbf{(3p)}.
Răspuns: $7035, 7230, 7335, 7530, 7635, 7830, 7935$ \textbf{(1p)}.""",
r"""a) $45 = 5\cdot 9$: $b\in\{0,5\}$ și $10+a+b$ multiplu de 9 \textbf{(2p)}. $b = 0$: $a = 8$ ($202680$); $b = 5$: $a = 3$ ($202635$). Cel mai mic: $202635$ \textbf{(2p)}.
b) $\overline{abab} = 100\cdot\overline{ab}+\overline{ab} = 101\cdot\overline{ab}$ \textbf{(3p)}.""",
r"""a) $\overline{abc}-\overline{cba} = 100a+c-100c-a = 99(a-c)$ \textbf{(2p)}.
b) $99(a-c) = 495$ dă $a-c = 5$ \textbf{(1p)}. Perechi $(a,c)$: $(6,1),(7,2),(8,3),(9,4)$ (și $(5,0)$, exclusă de $c\ne 0$); $b = 18-a-c$ trebuie să fie cifră: $(6,1)\to b = 11$ nu; $(7,2)\to 9$; $(8,3)\to 7$; $(9,4)\to 5$ \textbf{(3p)}.
Răspuns: $792, 873, 954$ \textbf{(1p)}.""",
]),

dict(nr=24, sapt=12, tema="Numere prime. Descompunere. Numărul divizorilor", sursa="L 3.2–3.3 (p. 124, 137), E II.5 (p. 97)",
probleme=[
r"""\begin{enumerate}[a)]
\item Descompuneți numărul $2025$ în factori primi și aflați câți divizori are.
\item Aflați cel mai mic număr natural care are exact $6$ divizori.
\end{enumerate}""",
r"""Aflați numerele prime $p$ pentru care $p+10$ și $p+20$ sunt, de asemenea, numere prime.""",
r"""\begin{enumerate}[a)]
\item Aflați numerele naturale $n$ pentru care $n+1$ divide $3n+7$.
\item Aflați numerele prime $a$ și $b$ pentru care $3a+5b = 31$.
\end{enumerate}""",
],
solutii=[
r"""a) $2025 = 3^4\cdot 5^2$ \textbf{(2p)}. Divizorii au forma $3^x\cdot 5^y$, $x\in\{0,\dots,4\}$, $y\in\{0,1,2\}$: $5\cdot 3 = 15$ divizori \textbf{(2p)}.
b) $6 = 6\cdot 1 = 3\cdot 2$: numărul are forma $p^5$ (cel mai mic $32$) sau $p^2\cdot q$ (cel mai mic $2^2\cdot 3 = 12$). Răspuns: $12$ (divizori $1,2,3,4,6,12$) \textbf{(3p)}.""",
r"""$p = 2$: $12$ nu e prim \textbf{(1p)}. $p = 3$: $13$ și $23$ sunt prime, convine \textbf{(2p)}.
$p > 3$: $p$ dă la împărțirea cu 3 restul 1 sau 2. Rest 1: $p+20$ dă restul 0, deci e multiplu de 3 mai mare ca 3, nu e prim. Rest 2: $p+10$ e multiplu de 3 \textbf{(3p)}.
Răspuns: $p = 3$ \textbf{(1p)}.""",
r"""a) $3n+7 = 3(n+1)+4$, deci $n+1$ divide $4$: $n+1\in\{1,2,4\}$, $n\in\{0,1,3\}$ \textbf{(4p)}.
b) $31$ impar, deci exact unul dintre $3a$, $5b$ e par, adică $a = 2$ sau $b = 2$. $a = 2$: $5b = 25$, $b = 5$; $b = 2$: $3a = 21$, $a = 7$. Răspuns: $(2,5)$ și $(7,2)$ \textbf{(3p)}.""",
]),

dict(nr=25, sapt=13, tema="Resturi la sume, produse și puteri", sursa="L 5.8 (p. 200), I cap. 2.5 (p. 14)",
probleme=[
r"""\begin{enumerate}[a)]
\item Ce rest dă numărul $2026\cdot 2027\cdot 2028+15$ la împărțirea cu $7$?
\item Ce rest dă numărul $2^{2026}$ la împărțirea cu $7$?
\end{enumerate}""",
r"""Un număr natural $n$ dă restul $5$ la împărțirea cu $9$.
\begin{enumerate}[a)]
\item Ce rest dă $n^2$ la împărțirea cu $9$?
\item Ce rest dă $n^2+3n$ la împărțirea cu $9$?
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Aflați cel mai mic număr natural care, împărțit la $4$, $5$ și $6$, dă resturile $3$, $4$, respectiv $5$.
\item Câte numere de trei cifre au această proprietate?
\end{enumerate}""",
],
solutii=[
r"""Regula: restul unei sume (al unui produs) se obține din resturile termenilor (factorilor) \textbf{(1p)}.
a) $2026, 2027, 2028$ dau resturile $3, 4, 5$; $3\cdot 4\cdot 5 = 60$ dă restul $4$; $4+15 = 19$ dă restul $5$ \textbf{(3p)}.
b) $2^3 = 8$ dă restul 1, deci resturile puterilor lui 2 se repetă: $2, 4, 1$. $2026 = 3\cdot 675+1$, restul este $2$ \textbf{(3p)}.""",
r"""$n = 9q+5$ \textbf{(1p)}.
a) $n^2$ dă același rest ca $5\cdot 5 = 25$, adică $7$ \textbf{(3p)}.
b) $n^2+3n$: $25+15 = 40$, restul $4$ \textbf{(3p)}.""",
r"""a) Observăm că $n+1$ se divide cu $4$, $5$ și $6$ (resturile sunt cu 1 mai mici decât împărțitorii) \textbf{(2p)}. Cel mai mic multiplu comun nenul al lui $4, 5, 6$ este $60$, deci $n = 59$ \textbf{(2p)}.
b) $n = 60k-1$, cu $100\le 60k-1\le 999$, adică $k\in\{2,\dots,16\}$: $15$ numere \textbf{(3p)}.""",
]),

dict(nr=26, sapt=13, tema="Resturile pătratelor perfecte", sursa="L 1.6 (p. 59)",
probleme=[
r"""\begin{enumerate}[a)]
\item Arătați că un pătrat perfect dă la împărțirea cu $3$ restul $0$ sau $1$.
\item Arătați că numărul $3^{2026}+2$ nu este pătrat perfect. (Atenție: ultima lui cifră este $1$!)
\end{enumerate}""",
r"""Arătați că suma pătratelor a trei numere naturale consecutive nu este pătrat perfect.""",
r"""\begin{enumerate}[a)]
\item Arătați că un pătrat perfect dă la împărțirea cu $4$ restul $0$ sau $1$.
\item Arătați că nu există numere naturale $a$ și $b$ cu $a^2+b^2 = 2027$.
\item Arătați că suma pătratelor a două numere impare nu este pătrat perfect.
\end{enumerate}""",
],
solutii=[
r"""a) $n = 3k$, $3k+1$ sau $3k+2$; $n^2$ dă același rest ca $0$, $1$, respectiv $4$, adică $0$, $1$, $1$ \textbf{(3p)}.
b) $3^{2026}$ se divide cu 3, deci $3^{2026}+2$ dă restul $2$ la împărțirea cu 3, deci nu e pătrat perfect \textbf{(4p)}. (Metoda ultimei cifre nu merge aici: ultima cifră $1$ e posibilă la pătrate.)""",
r"""Numerele: $n-1, n, n+1$ (cu $n\ge 1$). $(n-1)^2+n^2+(n+1)^2 = 3n^2+2$ \textbf{(4p)}.
Acest număr dă restul $2$ la împărțirea cu $3$, deci nu e pătrat perfect (punctul a de la problema 1) \textbf{(3p)}.""",
r"""a) $n$ par: $n^2 = 4k^2$, rest 0; $n$ impar, $n = 2k+1$: $n^2 = 4k^2+4k+1$, rest 1 \textbf{(2p)}.
b) $a^2+b^2$ dă la împărțirea cu 4 restul $0$, $1$ sau $2$, dar $2027 = 4\cdot 506+3$ dă restul $3$ \textbf{(3p)}.
c) Suma dă restul $1+1 = 2$ la împărțirea cu 4, imposibil pentru un pătrat \textbf{(2p)}.""",
]),

dict(nr=27, sapt=14, tema="SIMULARE etapa pe sectoare – 3 ore", sursa="Olimpiada, etapa județeană/pe sectoare, 7 martie 2026",
simulare=r"""\textbf{Aceasta nu este o fișă de o oră, ci o simulare completă de concurs.}
\begin{itemize}
\item Folosiți subiectul olimpiadei, etapa județeană/a sectoarelor, 7 martie 2026, clasa a V-a (4 probleme), descărcat de la linkul din plan.
\item Condiții de concurs: 3 ore, fără calculator, fără ajutor, redactare completă pe foaie.
\item Corectare: 0–7 puncte pe problemă, după baremul oficial (publicat împreună cu subiectul).
\item Problemele cu sub 4 puncte trec în caietul de greșeli și se refac înainte de concurs.
\end{itemize}
\textbf{Atenție:} la etapa pe sectoare intră și divizibilitatea, fracțiile simple și elementele de geometrie din programa școlară.""",
solutii=[
r"""\textbf{Răspunsuri, conform baremului oficial publicat:}
P1: Raul a prins $4$ pești, Sebi $8$.
P2: restul este $8$ ($\overline{ab} = 14$, $2024 = 14\cdot 144+8$).
P3: a) nu există; b) $399, 498, 597, 696$.
P4: a) $x = 7$; b) $x\in\{3,7,11\}$."""
]),

dict(nr=28, sapt=14, tema="Fracții simple în probleme", sursa="L cap. 4 (p. 149), E IV.1 (p. 187)",
probleme=[
r"""Ana are $\dfrac{3}{4}$ din suma de bani pe care o are Bogdan. După ce Bogdan îi dă Anei $10$ lei, cei doi au sume egale. Câți lei a avut fiecare la început?""",
r"""\begin{enumerate}[a)]
\item Comparați fracțiile $\dfrac{2025}{2026}$ și $\dfrac{2026}{2027}$.
\item Aflați numerele naturale $n$ pentru care fracția $\dfrac{n+5}{n+1}$ este egală cu un număr natural.
\end{enumerate}""",
r"""Un turist parcurge un drum în trei zile. În prima zi parcurge $\dfrac{1}{3}$ din drum, a doua zi jumătate din rest, iar a treia zi ultimii $24$ km. Cât de lung este drumul?""",
],
solutii=[
r"""Metoda figurativă: împărțim banii lui Bogdan în 4 părți egale; Ana are 3 astfel de părți \textbf{(2p)}.
După transfer sumele sunt egale, deci diferența inițială ($1$ parte) este $2\cdot 10 = 20$ lei \textbf{(3p)}.
Bogdan: $80$ de lei, Ana: $60$ de lei \textbf{(2p)}. Verificare: $70$ și $70$.""",
r"""a) $\dfrac{2025}{2026} = 1-\dfrac{1}{2026}$ și $\dfrac{2026}{2027} = 1-\dfrac{1}{2027}$. Cum $\dfrac{1}{2026} > \dfrac{1}{2027}$, prima fracție este mai mică \textbf{(3p)}.
b) $\dfrac{n+5}{n+1} = 1+\dfrac{4}{n+1}$, deci $n+1$ divide $4$: $n\in\{0,1,3\}$ \textbf{(4p)}.""",
r"""După prima zi rămân $\dfrac{2}{3}$ din drum; a doua zi parcurge jumătate, adică $\dfrac{1}{3}$ \textbf{(3p)}.
A treia zi rămâne $\dfrac{1}{3}$ din drum, care înseamnă $24$ km, deci drumul are $72$ km \textbf{(4p)}.
\textit{Notă: dacă fracțiile nu au fost încă predate la școală, amânați această fișă.}""",
]),
]

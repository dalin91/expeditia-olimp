"""Bloc A: fișele 1-14 (spre Concursul Nicolae Popescu)."""

FISE_A = [
dict(nr=1, sapt=1, tema="Calcul cu puteri și sume Gauss", sursa="L 1.1 (p. 7), D „Folosește o formulă” (p. 30)",
probleme=[
r"""Se consideră numerele
\[ x = \left(2^{31}+2^{30}+2^{29}\right) : \left(7\cdot 2^{27}\right) \quad\text{și}\quad y = (1+3+5+\dots+99):25. \]
\begin{enumerate}[a)]
\item Calculați $x$ și $y$.
\item Arătați că $x\cdot y$ este pătrat perfect.
\item Arătați că numărul $x^{n+1}\cdot y^{n}$ este pătrat perfect, oricare ar fi numărul natural $n$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Calculați $S = 1+2-3+4+5-6+7+8-9+\dots+97+98-99$.
\item Aflați numărul natural $n$ pentru care $1+2+3+\dots+n = 1953$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că numărul $A = 2^{2026}+2^{2025}+2^{2024}$ se divide cu $7$.
\item Arătați că numărul $B = 3^{n+2}\cdot 2^{n} + 3^{n}\cdot 2^{n+3}$ se divide cu $17$, oricare ar fi numărul natural $n$.
\end{enumerate}""",
],
solutii=[
r"""a) $2^{31}+2^{30}+2^{29} = 2^{29}(4+2+1) = 7\cdot 2^{29}$, deci $x = 7\cdot 2^{29} : (7\cdot 2^{27}) = 2^2 = 4$ \textbf{(2p)}.
$1+3+\dots+99$ are $50$ de termeni, suma este $50\cdot(1+99):2 = 2500$, deci $y = 100$ \textbf{(2p)}.
b) $x\cdot y = 400 = 20^2$ \textbf{(1p)}.
c) $4^{n+1}\cdot 100^{n} = (2^{n+1})^2\cdot(10^{n})^2 = (2^{n+1}\cdot 10^{n})^2$ \textbf{(2p)}.""",
r"""a) Grupăm câte trei: $(3k-2)+(3k-1)-3k = 3k-3$, pentru $k = 1,2,\dots,33$ \textbf{(2p)}.
$S = 3\cdot(0+1+2+\dots+32) = 3\cdot 528 = 1584$ \textbf{(2p)}.
b) $n(n+1):2 = 1953$, deci $n(n+1) = 3906 = 62\cdot 63$, adică $n = 62$ \textbf{(3p)}. (Produsul a două numere consecutive crește odată cu $n$, deci soluția este unică.)""",
r"""a) $A = 2^{2024}(2^2+2+1) = 7\cdot 2^{2024}$, deci $7 \mid A$ \textbf{(3p)}.
b) $B = 3^n\cdot 2^n\cdot(3^2+2^3) = 6^n\cdot 17$, deci $17 \mid B$ \textbf{(4p)}.
\textit{Ideea-cheie: factor comun cu puterea cea mai mică.}""",
]),

dict(nr=2, sapt=1, tema="Compararea puterilor", sursa="L 1.4 (p. 38), E II.3 (p. 68)",
probleme=[
r"""Comparați numerele:
\begin{enumerate}[a)]
\item $2^{300}$ și $3^{200}$;
\item $63^{12}$ și $17^{18}$;
\item Ordonați crescător numerele $a = 2^{100}$, $b = 3^{75}$, $c = 5^{50}$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Comparați $A = 2^{100}+2^{101}+2^{102}$ cu $B = 2^{103}$.
\item Comparați $S = 1+2+2^2+2^3+\dots+2^{99}$ cu $2^{100}$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Câte numere naturale $n$ verifică inegalitățile $2^{30} < 8^{n} < 4^{25}$?
\item Aflați cel mai mic număr natural $n$ pentru care $2^{n} > 1\,000\,000$.
\end{enumerate}""",
],
solutii=[
r"""a) $2^{300} = 8^{100}$, $3^{200} = 9^{100}$, deci $2^{300} < 3^{200}$ \textbf{(2p)}.
b) Termen intermediar: $63^{12} < 64^{12} = 2^{72} = 16^{18} < 17^{18}$ \textbf{(3p)}.
c) $a = 16^{25}$, $b = 27^{25}$, $c = 25^{25}$, deci $a < c < b$ \textbf{(2p)}.""",
r"""a) $A = 2^{100}(1+2+4) = 7\cdot 2^{100}$, $B = 8\cdot 2^{100}$, deci $A < B$ \textbf{(3p)}.
b) $2S = 2+2^2+\dots+2^{100}$. Scăzând, $2S - S = 2^{100}-1$, deci $S = 2^{100}-1 < 2^{100}$ \textbf{(4p)}.
\textit{Trucul „dublează și scade” trebuie reținut: apare des.}""",
r"""a) $2^{30} < 2^{3n} < 2^{50}$, deci $30 < 3n < 50$, adică $n\in\{11,12,13,14,15,16\}$: \textbf{6 numere} \textbf{(4p)}.
b) $2^{10} = 1024$, deci $2^{20} = 1024^2 > 1000^2 = 10^6$ \textbf{(2p)}, iar $2^{19} = 524\,288 < 10^6$. Răspuns: $n = 20$ \textbf{(1p)}.""",
]),

dict(nr=3, sapt=2, tema="Ultima cifră a unei puteri", sursa="L 1.5 (p. 48), E II.6 (p. 111)",
probleme=[
r"""\begin{enumerate}[a)]
\item Aflați ultima cifră a numărului $7^{2026}$.
\item Aflați ultima cifră a numărului $2^{2026}+3^{2027}+8^{2028}$.
\item Arătați că numărul $4^{2027}+9^{2026}$ se divide cu $5$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Aflați ultima cifră a sumei $S = 1+3+3^2+3^3+\dots+3^{2026}$.
\item Arătați că numărul $N = 2^{4n+1}+3^{4n+1}$ se divide cu $5$, oricare ar fi numărul natural $n$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că numărul $a = 3^{2026}+2028$ nu este pătrat perfect.
\item Aflați cifrele $x$ pentru care numărul $2^{2026}+x^{2026}$ se divide cu $10$.
\end{enumerate}""",
],
solutii=[
r"""Ultimele cifre ale puterilor lui $2,3,7,8$ se repetă din 4 în 4; ale lui $4$ și $9$ din 2 în 2.
a) $7^1,7^2,7^3,7^4$ se termină în $7,9,3,1$. $2026 = 4\cdot 506+2$, deci ultima cifră este $9$ \textbf{(2p)}.
b) $2^{2026}$: $4$; $3^{2027}$ ($2027 = 4\cdot 506+3$): $7$; $8^{2028}$ ($2028$ divizibil cu 4): $6$. $4+7+6 = 17$, ultima cifră $7$ \textbf{(3p)}.
c) $4^{\text{impar}}$ se termină în $4$, $9^{\text{par}}$ în $1$; suma se termină în $5$ \textbf{(2p)}.""",
r"""a) Ultimele cifre ale lui $3^0,3^1,3^2,3^3$ sunt $1,3,9,7$ (sumă $20$, se termină în $0$) \textbf{(2p)}.
Avem $2027$ de termeni $= 4\cdot 506 + 3$. Cele 506 grupe complete dau ultima cifră $0$, iar ultimii trei termeni ($3^{2024},3^{2025},3^{2026}$) se termină în $1,3,9$ \textbf{(2p)}.
Ultima cifră: $1+3+9 = 13 \Rightarrow 3$ \textbf{(1p)}.
b) $2^{4n+1}$ se termină în $2$, $3^{4n+1}$ în $3$, suma în $5$ \textbf{(2p)}.""",
r"""a) $3^{2026}$ se termină în $9$, $2028$ în $8$, deci $a$ se termină în $7$ \textbf{(2p)}. Un pătrat perfect se termină doar în $0,1,4,5,6,9$ \textbf{(2p)}.
b) $2^{2026}$ se termină în $4$, deci $x^{2026}$ trebuie să se termine în $6$. Exponentul $2026$ este par și nu e multiplu de 4: $4^{2026}\to 6$, $6^{2026}\to 6$, celelalte cifre nu dau $6$ (ex. $2\to 4$, $8\to 4$). Răspuns: $x\in\{4,6\}$ \textbf{(3p)}.""",
]),

dict(nr=4, sapt=2, tema="Zerouri finale. Ultimele două cifre. Câte cifre are un număr", sursa="D „Ultimele cifre ale unui număr natural” (p. 134)",
probleme=[
r"""\begin{enumerate}[a)]
\item În câte zerouri se termină numărul $1\cdot 2\cdot 3\cdot\ldots\cdot 100$?
\item În câte zerouri se termină numărul $25\cdot 26\cdot 27\cdot\ldots\cdot 100$?
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Aflați ultimele două cifre ale numărului $5^{2026}$.
\item Aflați ultimele două cifre ale numărului $2^{2026}\cdot 5^{2025} + 7^4$.
\item Aflați ultima cifră nenulă a numărului $2^{10}\cdot 5^{8}\cdot 3$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Câte cifre are numărul $N = 2^{30}\cdot 5^{27}$?
\item Câte cifre are numărul $M = 4^{15}\cdot 5^{32}$?
\item Calculați suma cifrelor numărului $10^{25}-1$.
\end{enumerate}""",
],
solutii=[
r"""Un zero final vine dintr-un factor $10 = 2\cdot 5$; factorii 2 sunt mai mulți, deci numărăm factorii 5.
a) Multipli de 5 până la 100: $20$; multipli de 25: $4$ (fiecare mai aduce un 5). Total $24$ zerouri \textbf{(3p)}.
b) Multipli de 5 între 25 și 100: $25,30,\dots,100$, adică $16$; multipli de 25: $25,50,75,100$, adică $4$. Total $20$ \textbf{(4p)}.""",
r"""a) $5^2 = 25$, $25\cdot 5 = 125$, … orice $5^n$ cu $n\ge 2$ se termină în $25$ \textbf{(2p)}.
b) $2^{2026}\cdot 5^{2025} = 2\cdot 10^{2025}$, se termină în $00$; $7^4 = 2401$. Suma se termină în $01$ \textbf{(3p)}.
c) $2^{10}\cdot 5^8\cdot 3 = 2^2\cdot 3\cdot 10^8 = 12\cdot 10^8$; ultima cifră nenulă este $2$ \textbf{(2p)}.""",
r"""a) $N = 2^3\cdot 10^{27} = 8\underbrace{00\dots0}_{27}$: $28$ de cifre \textbf{(3p)}.
b) $M = 2^{30}\cdot 5^{32} = 25\cdot 10^{30}$: $32$ de cifre \textbf{(2p)}.
c) $10^{25}-1 = \underbrace{99\dots9}_{25}$, suma cifrelor $9\cdot 25 = 225$ \textbf{(2p)}.""",
]),

dict(nr=5, sapt=3, tema="Ecuații cu cifre", sursa="L 1.3 (p. 29), D „Găsește și rezolvă ecuația” (p. 23)",
probleme=[
r"""Aflați numerele de forma $\overline{ab}$, cu $a > b$, pentru care $\overline{ab}+\overline{ba} = 121$.""",
r"""Aflați numerele de forma $\overline{abc}$ pentru care $\overline{abc} = 26\cdot(a+b+c)$.""",
r"""\begin{enumerate}[a)]
\item Aflați numerele de forma $\overline{ab}$ pentru care $\overline{ab} = 2\cdot a\cdot b$.
\item Aflați numerele de forma $\overline{ab}$ pentru care $\overline{ab} = a\cdot b + a + b$.
\end{enumerate}""",
],
solutii=[
r"""$\overline{ab}+\overline{ba} = 10a+b+10b+a = 11(a+b) = 121$, deci $a+b = 11$ \textbf{(3p)}.
Cifrele $a,b$ sunt nenule ($\overline{ba}$ are două cifre). Cu $a > b$: $(6,5),(7,4),(8,3),(9,2)$ \textbf{(3p)}.
Răspuns: $65, 74, 83, 92$ \textbf{(1p)}.""",
r"""$100a+10b+c = 26a+26b+26c \Rightarrow 74a = 16b+25c$ \textbf{(2p)}.
$16b+25c \le 16\cdot 9 + 25\cdot 9 = 369$, deci $a\le 4$ \textbf{(1p)}. $74a$ și $16b$ sunt pare, deci $c$ este par \textbf{(1p)}.
Verificând $a = 1,2,3,4$: $a = 2$: $148 = 16b+25c$, cu $c = 4$, $b = 3$; $a = 4$: $296 = 16b+25c$, cu $c = 8$, $b = 6$. Pentru $a = 1$ și $a = 3$ nu există soluții \textbf{(2p)}.
Răspuns: $234$ și $468$ \textbf{(1p)}. Verificare: $26\cdot 9 = 234$, $26\cdot 18 = 468$.""",
r"""a) $10a+b = 2ab \Rightarrow b(2a-1) = 10a$. Încercăm $a = 1,\dots,9$: doar $a = 3$ dă $b = 30:5 = 6$. Răspuns: $36$ \textbf{(4p)}.
b) $10a+b = ab+a+b \Rightarrow 9a = ab \Rightarrow b = 9$ ($a\ne 0$). Răspuns: $19,29,\dots,99$ (9 numere) \textbf{(3p)}.""",
]),

dict(nr=6, sapt=3, tema="Răsturnate și vârste scrise cu cifre", sursa="E II.9 (p. 152)",
probleme=[
r"""Aflați numerele de forma $\overline{ab}$ pentru care $\overline{ab}+\overline{ba}$ este pătrat perfect.""",
r"""Vârsta bunicului este un număr de două cifre. Dacă inversăm cifrele, obținem vârsta nepotului. Diferența vârstelor lor este $54$ de ani. Peste câțiva ani, bunicul va avea de trei ori vârsta nepotului. Aflați vârstele lor de acum și peste câți ani se va întâmpla acest lucru.""",
r"""Câte numere de forma $\overline{ab}$ (cu $b\ne 0$) au proprietatea că $\overline{ab}-\overline{ba}$ este o putere a lui $3$ (adică $3^n$, $n$ natural)?""",
],
solutii=[
r"""$\overline{ab}+\overline{ba} = 11(a+b)$ \textbf{(2p)}. Ca să fie pătrat perfect, cum $11$ e prim, trebuie $a+b$ multiplu de $11$; cum $2\le a+b\le 18$, rezultă $a+b = 11$ \textbf{(3p)} (și suma devine $121 = 11^2$).
Răspuns: $29,38,47,56,65,74,83,92$ \textbf{(2p)}.""",
r"""$\overline{ab}-\overline{ba} = 9(a-b) = 54$, deci $a-b = 6$: posibil $71/17$, $82/28$, $93/39$ ($b\ne 0$) \textbf{(2p)}.
Diferența de vârstă rămâne mereu $54$. Când bunicul are de trei ori vârsta nepotului, diferența este de două ori vârsta nepotului, deci nepotul are $27$ de ani \textbf{(3p)}.
Nepotul are acum $17$, $28$ sau $39$; doar $17 < 27$, deci acum: bunicul $71$, nepotul $17$; peste $10$ ani \textbf{(2p)}.""",
r"""$\overline{ab}-\overline{ba} = 9(a-b) = 3^n$, deci $a-b$ este putere a lui 3: $a-b\in\{1,3,9\}$ \textbf{(3p)}.
$a-b = 9$ înseamnă $b = 0$, exclus. $a-b = 1$: $21,32,\dots,98$ (8 numere). $a-b = 3$: $41,52,63,74,85,96$ (6 numere) \textbf{(3p)}.
Răspuns: $14$ numere \textbf{(1p)}.""",
]),

dict(nr=7, sapt=4, tema="Împărțirea cu rest", sursa="L 1.2 (p. 17)",
probleme=[
r"""Aflați suma tuturor numerelor naturale nenule care, împărțite la $13$, dau câtul egal cu restul.""",
r"""Împărțind numărul natural $a$ la numărul natural $b$ obținem câtul $5$ și restul $12$. Suma dintre deîmpărțit, împărțitor, cât și rest este $221$. Aflați $a$ și $b$.""",
r"""Aflați numerele de două cifre care, împărțite la suma cifrelor lor, dau câtul $4$ și restul $3$.""",
],
solutii=[
r"""$n = 13r + r = 14r$, cu $r < 13$ \textbf{(2p)}. $r\ne 0$ (numere nenule), deci $r = 1,\dots,12$ \textbf{(2p)}.
Suma: $14(1+2+\dots+12) = 14\cdot 78 = 1092$ \textbf{(3p)}.""",
r"""$a = 5b+12$, cu $b > 12$ \textbf{(1p)}. $a+b+5+12 = 221 \Rightarrow 6b+12+17 = 221 \Rightarrow 6b = 192$, $b = 32$ \textbf{(4p)}.
$a = 172$. Verificare: $172 = 5\cdot 32+12$ și $12 < 32$ \textbf{(2p)}.""",
r"""$10a+b = 4(a+b)+3 \Rightarrow 6a = 3b+3 \Rightarrow b = 2a-1$ \textbf{(2p)}.
Candidați: $11, 23, 35, 47, 59$ \textbf{(2p)}.
\textbf{Capcana}: restul trebuie să fie mai mic decât împărțitorul. La $11$, împărțitorul este $2$, iar restul $3 \ge 2$, deci $11$ nu convine \textbf{(2p)}.
Răspuns: $23, 35, 47, 59$ \textbf{(1p)}.""",
]),

dict(nr=8, sapt=4, tema="Împărțirea la un număr scris cu cifre", sursa="E II.2 (p. 61), D (p. 45)",
probleme=[
r"""Împărțind numărul $\overline{abcd}$ la $\overline{ab}$ obținem câtul $104$ și restul $19$. Aflați numărul $\overline{abcd}$.""",
r"""Aflați numerele de trei cifre care, împărțite la răsturnatul lor, dau câtul $7$. (Răsturnatul lui $\overline{abc}$ este $\overline{cba}$, cu $c\ne 0$.)""",
r"""Două numere naturale au diferența $30$. Împărțite la $9$, respectiv la $7$, ele dau același cât și același rest. Aflați toate perechile de astfel de numere.""",
],
solutii=[
r"""$\overline{abcd} = 100\cdot\overline{ab}+\overline{cd} = 104\cdot\overline{ab}+19 \Rightarrow \overline{cd} = 4\cdot\overline{ab}+19$ \textbf{(3p)}.
$\overline{cd}\le 99 \Rightarrow \overline{ab}\le 20$; restul $19 < \overline{ab} \Rightarrow \overline{ab}\ge 20$ \textbf{(3p)}.
Deci $\overline{ab} = 20$, $\overline{cd} = 99$, numărul este $2099$ \textbf{(1p)}.""",
r"""$\overline{abc}\ge 7\cdot\overline{cba}\ge 700c$, deci $c = 1$; numărul este $\overline{ab1}$, împărțitorul $\overline{1ba}$ \textbf{(2p)}.
Trebuie $7\cdot\overline{1ba}\le\overline{ab1}$. Pentru $a\le 7$: $\overline{ab1}\le 701+10b < 749+70b\le 7\cdot\overline{1ba}$, imposibil, deci $a\in\{8,9\}$ \textbf{(1p)}.
$a = 8$: $801+10b\ge 756+70b$ dă $b = 0$: $801 = 7\cdot 108+45$, iar $45 < 108$ \textbf{(1p)}.
$a = 9$: $901+10b\ge 763+70b$ dă $b\le 2$. $b = 0$: $901 = 8\cdot 109+29$, câtul este 8, nu convine; $b = 1$: $911 = 7\cdot 119+78$; $b = 2$: $921 = 7\cdot 129+18$ \textbf{(2p)}.
Răspuns: $801, 911, 921$ \textbf{(1p)}.""",
r"""$a = 9c+r$, $b = 7c+r$, $r < 7$ \textbf{(2p)}. $a-b = 2c = 30$, deci $c = 15$ \textbf{(2p)}.
$r\in\{0,1,\dots,6\}$: perechile $(135+r,\,105+r)$, adică $(135,105),(136,106),\dots,(141,111)$: 7 perechi \textbf{(3p)}.""",
]),

dict(nr=9, sapt=5, tema="Așezări pe cerc. Media", sursa="L 5.5 (p. 186), E I.7 (p. 37)",
probleme=[
r"""Numerele $1,2,\dots,10$ sunt așezate pe un cerc, într-o ordine oarecare.
\begin{enumerate}[a)]
\item Arătați că există două numere vecine cu suma cel puțin $11$.
\item Arătați că există chiar două numere vecine cu suma cel puțin $12$.
\end{enumerate}""",
r"""Numerele $1,2,\dots,9$ se așază într-un tabel cu 3 linii și 3 coloane.
\begin{enumerate}[a)]
\item Se poate ca sumele de pe cele trei linii să fie trei numere consecutive? Dacă da, dați un exemplu.
\item Se poate ca toate cele trei sume de pe linii să fie numere pare?
\end{enumerate}""",
r"""Numerele $1,2,\dots,8$ sunt așezate pe un cerc.
\begin{enumerate}[a)]
\item Arătați că, oricum le-am așeza, există trei numere vecine cu suma cel puțin $14$.
\item Găsiți o așezare în care suma oricăror trei numere vecine este cel mult $15$.
\end{enumerate}""",
],
solutii=[
r"""a) Sunt $10$ perechi de vecini; fiecare număr apare în $2$ perechi, deci suma tuturor perechilor este $2\cdot 55 = 110$ \textbf{(2p)}. Dacă toate perechile ar avea suma $\le 10$, totalul ar fi $\le 100$, fals \textbf{(1p)}.
b) Dacă toate perechile ar avea suma $\le 11$, cum media este $11$, toate ar avea suma exact $11$ \textbf{(2p)}. Atunci, după $x$ urmează $11-x$, apoi din nou $x$, deci $x$ ar apărea de două ori, imposibil \textbf{(2p)}.""",
r"""a) Da. Suma totală $45 = 14+15+16$ \textbf{(2p)}. Exemplu: liniile $(1,5,8)$, $(2,6,7)$, $(3,4,9)$ \textbf{(2p)}.
b) Nu: suma a trei numere pare este pară, dar $45$ este impar \textbf{(3p)}.""",
r"""a) Sunt $8$ triplete de vecini, fiecare număr apare în $3$, deci suma lor este $3\cdot 36 = 108$ \textbf{(2p)}. Media este $13{,}5$, deci un triplet are suma $\ge 14$ \textbf{(2p)}.
b) Exemplu: $1,5,6,2,7,3,4,8$ (în cerc). Tripletele au sumele $12,13,15,12,14,15,13,14$ \textbf{(3p)}.
\textit{Notă pentru părinte: se poate demonstra că 15 este cea mai mică valoare posibilă, dar la b) se cere doar exemplul.}""",
]),

dict(nr=10, sapt=5, tema="Paritate: „nu se poate” și „găsește un exemplu”", sursa="L 5.3 (p. 177), I cap. 2.1–2.2 (p. 5–9)",
probleme=[
r"""Pe tablă sunt scrise numerele $1,2,3,\dots,20$. La fiecare pas ștergem două numere și scriem în locul lor diferența lor (cel mare minus cel mic). După $19$ pași rămâne un singur număr. Arătați că acest număr nu poate fi $1$.""",
r"""\begin{enumerate}[a)]
\item Se pot alege $5$ numere impare cu suma $100$?
\item Se pot alege $10$ numere naturale nenule, diferite, cu suma $50$?
\item Dar $10$ numere naturale diferite (zero este permis) cu suma $50$?
\end{enumerate}""",
r"""Numerele $1,2,\dots,10$ se scriu într-un tabel cu 2 linii și 5 coloane.
\begin{enumerate}[a)]
\item Se poate ca toate coloanele să aibă aceeași sumă?
\item Se poate ca cele două linii să aibă aceeași sumă?
\item Se poate ca sumele celor 5 coloane să fie cinci numere consecutive?
\end{enumerate}""",
],
solutii=[
r"""Suma numerelor de pe tablă este la început $210$, număr par \textbf{(2p)}.
Când ștergem $a$ și $b$ și scriem $a-b$, suma scade cu $2b$, deci paritatea sumei nu se schimbă (\emph{invariant}) \textbf{(3p)}.
La final suma este numărul rămas, care trebuie să fie par, deci nu poate fi $1$ \textbf{(2p)}.""",
r"""a) Nu: suma a 5 numere impare este impară \textbf{(2p)}.
b) Nu: cea mai mică sumă posibilă este $1+2+\dots+10 = 55 > 50$ \textbf{(2p)}.
c) Da: $0+1+2+\dots+8 = 36$, iar al zecelea număr este $14$ \textbf{(3p)}.""",
r"""a) Da: suma $55$ împărțită la 5 coloane dă $11$; coloanele $(1,10),(2,9),(3,8),(4,7),(5,6)$ \textbf{(2p)}.
b) Nu: $55$ este impar, nu se poate împărți în două sume egale \textbf{(2p)}.
c) Da: $m+(m+1)+\dots+(m+4) = 55 \Rightarrow m = 9$, sumele $9,10,11,12,13$. Exemplu: coloanele $(1,8),(3,7),(5,6),(2,10),(4,9)$ \textbf{(3p)}.""",
]),

dict(nr=11, sapt=6, tema="Pătrate perfecte", sursa="L 1.6 (p. 59), D (p. 54)",
probleme=[
r"""\begin{enumerate}[a)]
\item Arătați că numărul $5^{2026}+2$ nu este pătrat perfect.
\item Arătați că numărul $2^{2024}+2^{2027}$ este pătrat perfect.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că $S = 1+3+5+\dots+99$ este pătrat perfect.
\item Aflați numărul natural $n$ pentru care $1+3+5+\dots+(2n-1) = 2025$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că numărul $1\cdot 2\cdot 3\cdot\ldots\cdot 10 + 7$ nu este pătrat perfect.
\item Arătați că produsul a cinci numere naturale consecutive, adunat cu $3$, nu este niciodată pătrat perfect.
\end{enumerate}""",
],
solutii=[
r"""a) $5^{2026}$ se termină în $5$, deci numărul se termină în $7$; pătratele perfecte nu se termină în $7$ \textbf{(3p)}.
b) $2^{2024}(1+2^3) = 9\cdot 2^{2024} = (3\cdot 2^{1012})^2$ \textbf{(4p)}.""",
r"""a) Sunt $50$ de termeni, $S = 50\cdot 100:2 = 2500 = 50^2$ \textbf{(3p)}.
b) Suma primelor $n$ numere impare este $n\cdot(1+2n-1):2 = n^2$ \textbf{(3p)}. $n^2 = 2025 \Rightarrow n = 45$ \textbf{(1p)}.""",
r"""a) $1\cdot 2\cdot\ldots\cdot 10$ se termină în $0$, deci numărul se termină în $7$, nu e pătrat perfect \textbf{(3p)}.
b) Între 5 numere consecutive există unul divizibil cu $5$ și cel puțin unul par, deci produsul se termină în $0$ \textbf{(2p)}. Adunat cu $3$ se termină în $3$, iar pătratele perfecte nu se termină în $3$ \textbf{(2p)}.""",
]),

dict(nr=12, sapt=6, tema="Sume de pătrate și de cuburi", sursa="E II.7–II.8 (p. 121, 142)",
probleme=[
r"""\begin{enumerate}[a)]
\item Scrieți numărul $2026$ ca sumă de două pătrate perfecte.
\item Arătați că numărul $5^{2027}$ se poate scrie ca sumă de două pătrate perfecte nenule.
\item Arătați că numărul $9\cdot 8^{n}$ se poate scrie ca sumă de două cuburi perfecte nenule, pentru orice $n$ natural.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că $13^{2n+1}$ se poate scrie ca sumă de două pătrate perfecte nenule, pentru orice $n$ natural.
\item Arătați că $3^{2026}$ se poate scrie ca sumă de trei pătrate perfecte nenule.
\end{enumerate}""",
r"""Aflați numerele naturale nenule care, împărțite la $7$, dau restul egal cu pătratul câtului.""",
],
solutii=[
r"""a) $2026 = 2025+1 = 45^2+1^2$ \textbf{(2p)}.
b) $5^{2027} = 5\cdot (5^{1013})^2 = (2^2+1^2)(5^{1013})^2 = (2\cdot 5^{1013})^2+(5^{1013})^2$ \textbf{(3p)}.
c) $9 = 8+1 = 2^3+1^3$, iar $8^n = (2^n)^3$, deci $9\cdot 8^n = (2\cdot 2^n)^3+(2^n)^3$ \textbf{(2p)}.""",
r"""a) $13 = 9+4$, deci $13^{2n+1} = 13\cdot(13^n)^2 = (3\cdot 13^n)^2+(2\cdot 13^n)^2$ \textbf{(3p)}.
b) $9 = 4+4+1$, deci $3^{2026} = 9\cdot(3^{1012})^2 = (2\cdot 3^{1012})^2+(2\cdot 3^{1012})^2+(3^{1012})^2$ \textbf{(4p)}.
\textit{Ideea: scrii un număr mic ca sumă de pătrate, apoi înmulțești cu un pătrat.}""",
r"""$n = 7q+q^2$, cu $q^2 < 7$, deci $q\in\{0,1,2\}$ \textbf{(3p)}.
$q = 0$: $n = 0$ (exclus, nenul); $q = 1$: $n = 8$; $q = 2$: $n = 18$ \textbf{(3p)}.
Răspuns: $8$ și $18$ \textbf{(1p)}.""",
]),

dict(nr=13, sapt=7, tema="Fișă mixtă în stilul „Nicolae Popescu”", sursa="D „Probleme ca la concursuri” (p. 171)",
probleme=[
r"""\begin{enumerate}[a)]
\item În câte zerouri se termină numărul $1\cdot 2\cdot 3\cdot\ldots\cdot 2026$?
\item Aflați ultima cifră a numărului $2026^{2026}+2027^{2027}$.
\end{enumerate}""",
r"""Aflați numerele de forma $\overline{abc}$, cu toate cifrele impare, pentru care $\overline{abc} = a\cdot b\cdot c + 120$.""",
r"""Numerele $1,2,\dots,9$ sunt așezate pe un cerc.
\begin{enumerate}[a)]
\item Arătați că există trei numere vecine cu suma cel puțin $15$.
\item Arătați că există chiar trei numere vecine cu suma cel puțin $16$.
\end{enumerate}""",
],
solutii=[
r"""a) Factori 5: $\lfloor 2026:5\rfloor = 405$, $\lfloor 2026:25\rfloor = 81$, $\lfloor 2026:125\rfloor = 16$, $\lfloor 2026:625\rfloor = 3$. Total $505$ zerouri \textbf{(4p)}.
b) $2026^{2026}$ se termină în $6$; $7^{2027}$ ($2027 = 4\cdot 506+3$) se termină în $3$. Suma se termină în $9$ \textbf{(3p)}.""",
r"""Scriem egalitatea ca $a\cdot(100-bc)+10b+c = 120$ \textbf{(1p)}. Cum $bc\le 81$, avem $100-bc\ge 19$.
$a = 7$ sau $9$: membrul stâng $\ge 7\cdot 19 > 120$, imposibil \textbf{(1p)}.
$a = 5$: $5(100-bc)\le 120-11$ dă $bc\ge 79$, deci $b = c = 9$, dar $5\cdot 19+99 = 194\ne 120$. $a = 3$: $3(100-bc)\le 109$ dă $bc\ge 64$, deci $b = c = 9$, dar $3\cdot 19+99 = 156\ne 120$ \textbf{(2p)}.
$a = 1$: $10b+c-bc = 20$, adică $(b-1)(10-c) = 10$ \textbf{(2p)}. Cu $c$ impar, $10-c\in\{1,3,5,7,9\}$ și divide pe 10: $10-c = 5$ dă $c = 5$, $b = 3$; $10-c = 1$ dă $b = 11$, exclus.
Răspuns: $135$ (verificare: $1\cdot 3\cdot 5+120 = 135$) \textbf{(1p)}.""",
r"""a) 9 triplete, fiecare număr în 3 triplete: suma totală $3\cdot 45 = 135$, media $15$, deci un triplet are suma $\ge 15$ \textbf{(3p)}.
b) Dacă toate tripletele ar avea suma $\le 15$, cum media este $15$, toate ar avea suma exact $15$ \textbf{(1p)}.
Atunci $x_1+x_2+x_3 = x_2+x_3+x_4 \Rightarrow x_4 = x_1$: numerele s-ar repeta, imposibil \textbf{(3p)}.""",
]),

dict(nr=14, sapt=7, tema="SIMULARE „Nicolae Popescu” – 3 ore", sursa="Subiectul NP 2026 (atașat în conversație)",
simulare=r"""\textbf{Aceasta nu este o fișă de o oră, ci o simulare completă de concurs.}
\begin{itemize}
\item Folosiți subiectul Concursului „Nicolae Popescu” 2026, clasa a V-a (4 probleme, 3 ore), dacă elevul nu l-a văzut. Dacă l-a văzut, folosiți subiectul olimpiadei, etapa pe școală, București, 13 februarie 2026.
\item Condiții de concurs: masă liberă, fără calculator, ceas pornit, 3 ore. Fără ajutor.
\item Elevul scrie ciorna separat și redactează curat soluțiile pe foaie, ca la concurs.
\item Corectare: fiecare problemă 0–7 puncte. Răspunsurile de verificare pentru NP 2026 sunt în fișierul cu soluții.
\item A doua zi: discutați fiecare problemă la care a luat sub 4 puncte și treceți-o în caietul de greșeli.
\end{itemize}
\textbf{Strategie de exersat în simulare:} citește toate cele 4 probleme în primele 10 minute; începe cu cea care pare cea mai ușoară; dacă stai 25 de minute fără idee la o problemă, treci la alta și revino.""",
solutii=[
r"""\textbf{Răspunsuri NP 2026, clasa a V-a} (verificate prin calcul):
P1 a) rezultatul este $1$ (numărătorul și numitorul sunt ambele egale cu $2^{30}$); b) $41$ de zerouri ($34+6+1$ factori de 5).
P2: numerele sunt $601, 611, 841, 851$ (cu răsturnat de 3 cifre); dacă se acceptă răsturnatul cu zero în față ($370 \to 73$), se adaugă și $370$.
P3: $2026$ (cifra $0$ face produsul $0$).
P4 a) Pornind de la vecinul lui $1$, celelalte $9$ numere formează trei triplete de vecini disjuncte, cu suma totală $55-1 = 54$; media este $18$, deci unul are suma $\ge 18$. b) Exemplu: $1,4,9,5,3,7,8,2,6,10$ în cerc (verificat: toate sumele de trei vecine sunt $\le 18$)."""
]),
]

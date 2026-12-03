"""Bloc B: fișele 15-22 (spre etapa pe școală/locală a olimpiadei, București)."""

def G(q, opts, correct, why):
    """opts: list of 5 strings; correct: the exact correct option string."""
    letter = "ABCDE"[opts.index(correct)]
    return (q, opts, (letter, why))

FISE_B = [
dict(nr=15, sapt=8, tema="Suma cifrelor unui număr", sursa="L 1.5 (p. 48) și 5.9 (p. 201)",
probleme=[
r"""Notăm cu $s(n)$ suma cifrelor numărului $n$.
\begin{enumerate}[a)]
\item Aflați cel mai mic număr natural $n$ pentru care $s(n) = 50$.
\item Câte numere de trei cifre au suma cifrelor egală cu $5$?
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Aflați numerele naturale $n$ pentru care $n + s(n) = 100$.
\item Aflați numerele naturale $n$ pentru care $n + s(n) = 2027$.
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Arătați că nu există niciun număr natural $n$ pentru care $s(n) = s(n+1)$.
\item Aflați cel mai mic număr natural $n$ pentru care $s(n) - s(n+1) = 17$.
\end{enumerate}""",
],
solutii=[
r"""a) Un număr cu 5 cifre are suma cifrelor cel mult $45 < 50$, deci $n$ are cel puțin 6 cifre \textbf{(1p)}. Ca să fie cel mai mic, prima cifră trebuie să fie cât mai mică; celelalte 5 cifre dau cel mult $45$, deci prima cifră este cel puțin $5$ \textbf{(2p)}. Răspuns: $599\,999$ \textbf{(1p)}.
b) $a+b+c = 5$, $a\ge 1$. $a = 1$: $b+c = 4$, 5 variante; $a = 2$: 4; $a = 3$: 3; $a = 4$: 2; $a = 5$: 1. Total $15$ \textbf{(3p)}.""",
r"""a) $n < 100$, deci $s(n)\le 18$ și $n\ge 82$. Cu $n = \overline{ab}$: $11a+2b = 100$; $a = 8$ dă $b = 6$, $a = 9$ nu dă soluție. Răspuns: $86$ \textbf{(3p)}.
b) $n < 2027$, deci $s(n)\le 1+9+9+9 = 28$ și $n\ge 1999$ \textbf{(1p)}. $n = 1999$: $1999+28 = 2027$ \textbf{(1p)}. $n = \overline{20xy}$: $2002+11x+2y = 2027$, $11x+2y = 25$, deci $x = 1$, $y = 7$: $2017$ \textbf{(1p)}.
Răspuns: $1999$ și $2017$ \textbf{(1p)}.""",
r"""Dacă $n$ se termină în exact $k$ cifre de $9$, atunci $s(n+1) = s(n) - 9k + 1$ (cei $k$ de 9 devin 0, cifra din fața lor crește cu 1) \textbf{(2p)}.
a) $s(n+1) - s(n) = 1-9k$, care nu este niciodată $0$ \textbf{(2p)}.
b) $9k - 1 = 17$ dă $k = 2$: $n$ se termină în exact două cifre de 9. Cel mai mic este $99$ ($s(99) = 18$, $s(100) = 1$) \textbf{(3p)}.""",
]),

dict(nr=16, sapt=8, tema="Suma cifrelor + împărțire cu rest + caietul de greșeli", sursa="L 5.9 (p. 201), L 1.2 (p. 17)",
probleme=[
r"""Notăm cu $s(n)$ suma cifrelor lui $n$.
\begin{enumerate}[a)]
\item Arătați că nu există niciun număr natural $n$ pentru care $s(n) = s(n+5)$.
\item Câte numere de două cifre $n$ verifică $s(n+5) = s(n) - 4$?
\end{enumerate}""",
r"""Aflați câte numere de trei cifre, împărțite la $37$, dau restul egal cu câtul. Care este cel mai mare dintre ele?""",
r"""\textbf{Din caietul de greșeli.} Alege o problemă de la simularea „Nicolae Popescu” (sau de la concurs) la care ai luat sub 4 puncte. Rezolv-o din nou, complet, fără să te uiți la soluție.""",
],
solutii=[
r"""La adunarea cu $5$, dacă apar $k$ transporturi, $s(n+5) = s(n) + 5 - 9k$ \textbf{(2p)}.
a) Egalitatea ar cere $9k = 5$, imposibil \textbf{(2p)}.
b) $5 - 9k = -4$ dă $k = 1$: exact un transport. Cifra unităților $\ge 5$ și cifra zecilor $\le 8$ (dacă e $9$, apar două transporturi, ex. $95+5 = 100$). Zecile $1..8$, unitățile $5..9$: $8\cdot 5 = 40$ de numere \textbf{(3p)}.""",
r"""$n = 37q+q = 38q$, cu $q < 37$ \textbf{(2p)}. $100\le 38q\le 999$ dă $q\in\{3,4,\dots,26\}$ \textbf{(3p)}.
Sunt $24$ de numere; cel mai mare este $38\cdot 26 = 988$ ($988 = 37\cdot 26+26$) \textbf{(2p)}.""",
r"""Corectați după soluțiile fișei 14 sau după baremul concursului. Problema trece în caiet ca „rezolvată” doar dacă ia cel puțin 6 puncte.""",
]),

dict(nr=17, sapt=9, tema="Șiruri de numere", sursa="D „Descoperă o regulă!” (p. 152), D „Sume” (p. 144)",
probleme=[
r"""Se consideră șirul $3, 10, 17, 24, \dots$
\begin{enumerate}[a)]
\item Aflați al $100$-lea termen al șirului.
\item Este $2026$ termen al șirului? Dacă da, pe ce loc se află?
\item Calculați suma primilor $50$ de termeni.
\end{enumerate}""",
r"""Scriem numerele $1, 2, 3, \dots, 2026$ unul după altul: $123456789101112\ldots 2026$.
\begin{enumerate}[a)]
\item Câte cifre s-au scris?
\item Ce cifră se află pe locul $2026$?
\end{enumerate}""",
r"""Numerele naturale nenule se grupează astfel: $(1)$, $(2,3)$, $(4,5,6)$, $(7,8,9,10)$, \dots (grupa a $k$-a are $k$ numere).
\begin{enumerate}[a)]
\item În ce grupă se află numărul $2026$?
\item Calculați suma numerelor din grupa a $20$-a.
\end{enumerate}""",
],
solutii=[
r"""Termenul de pe locul $k$ este $3 + 7(k-1)$ \textbf{(1p)}.
a) $3+7\cdot 99 = 696$ \textbf{(2p)}.
b) $2026 - 3 = 2023 = 7\cdot 289$, deci da, pe locul $290$ \textbf{(2p)}.
c) Al 50-lea termen este $346$; suma $= 50\cdot(3+346):2 = 8725$ \textbf{(2p)}.""",
r"""a) $1$–$9$: $9$ cifre; $10$–$99$: $90\cdot 2 = 180$; $100$–$999$: $900\cdot 3 = 2700$; $1000$–$2026$: $1027\cdot 4 = 4108$. Total $6997$ \textbf{(3p)}.
b) Până la $99$ s-au scris $189$ cifre. Rămân $2026-189 = 1837 = 3\cdot 612+1$ cifre printre numerele de trei cifre \textbf{(2p)}. Se scriu complet $612$ numere ($100$–$711$), apoi prima cifră a lui $712$: \textbf{cifra 7} \textbf{(2p)}.""",
r"""a) Primele $k$ grupe conțin $1+2+\dots+k = k(k+1):2$ numere \textbf{(1p)}. Pentru $k = 63$: $2016$; pentru $k = 64$: $2080$. Deci $2026$ este în grupa a $64$-a \textbf{(3p)}.
b) Primele 19 grupe se termină cu $190$, deci grupa 20 conține $191, 192, \dots, 210$ \textbf{(2p)}. Suma: $20\cdot(191+210):2 = 4010$ \textbf{(1p)}.""",
]),

dict(nr=18, sapt=9, tema="Vârste și șiruri", sursa="L 5.2 (p. 170), E III.2 (p. 172)",
probleme=[
r"""O mamă are $37$ de ani, iar fiica ei $9$ ani.
\begin{enumerate}[a)]
\item Peste câți ani mama va avea de trei ori vârsta fiicei?
\item Cu câți ani în urmă mama avea de cinci ori vârsta fiicei?
\item Peste câți ani mama va avea dublul vârstei fiicei?
\end{enumerate}""",
r"""Vârsta unui tată se scrie $\overline{ab}$ ani, iar vârsta fiului său este $a$ ani. Peste $b$ ani, tatăl va avea de cinci ori vârsta fiului. Aflați vârstele lor de acum.""",
r"""Se consideră șirul $2, 7, 12, 17, \dots$
\begin{enumerate}[a)]
\item Este $2027$ termen al șirului? Dacă da, pe ce loc?
\item Arătați că niciun termen al șirului nu este pătrat perfect.
\end{enumerate}""",
],
solutii=[
r"""Diferența de vârstă este mereu $28$ de ani \textbf{(1p)}.
a) De trei ori: diferența $28$ = de două ori vârsta fiicei, deci fiica va avea $14$: peste $5$ ani \textbf{(2p)}.
b) De cinci ori: $28$ = de patru ori vârsta fiicei, fiica avea $7$: acum $2$ ani \textbf{(2p)}.
c) Dublul: fiica va avea $28$: peste $19$ ani \textbf{(2p)}.""",
r"""Peste $b$ ani: $\overline{ab}+b = 5(a+b)$, adică $10a+2b = 5a+5b$, deci $5a = 3b$ \textbf{(3p)}.
$3b$ trebuie să fie multiplu de 5, deci $b\in\{0,5\}$; $b = 0$ dă $a = 0$, imposibil; $b = 5$ dă $a = 3$ \textbf{(3p)}.
Tatăl are $35$ de ani, fiul $3$ ani (peste 5 ani: $40$ și $8$) \textbf{(1p)}.""",
r"""a) Termenul de pe locul $k$ este $2+5(k-1)$. $2027-2 = 2025 = 5\cdot 405$, deci da, pe locul $406$ \textbf{(3p)}.
b) Toți termenii se termină în $2$ sau $7$ (\,$5(k-1)$ se termină în 0 sau 5) \textbf{(2p)}; un pătrat perfect nu se termină în $2$ sau $7$ \textbf{(2p)}.""",
]),

dict(nr=19, sapt=10, tema="Metode aritmetice la nivel de concurs", sursa="L cap. 2 (p. 71–110), E cap. I (p. 11–36)",
probleme=[
r"""\begin{enumerate}[a)]
\item Într-o curte sunt găini și oi, în total $50$ de capete și $140$ de picioare. Câte oi sunt?
\item Cineva are $30$ de bancnote de $5$ lei și de $10$ lei, în valoare totală de $215$ lei. Câte bancnote de fiecare fel are?
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Mă gândesc la un număr. Îl înmulțesc cu $3$, scad $7$, împart rezultatul la $4$ și adun $9$. Obțin $20$. La ce număr m-am gândit?
\item Ana a cheltuit în prima zi jumătate din bani și încă $4$ lei, iar a doua zi jumătate din bani rămași și încă $4$ lei. I-au rămas $10$ lei. Câți lei a avut la început?
\end{enumerate}""",
r"""\begin{enumerate}[a)]
\item Un caiet și trei pixuri costă $22$ de lei, iar două caiete și cinci pixuri costă $39$ de lei. Cât costă un caiet și cât costă un pix?
\item O minge și un balon costă $30$ de lei, un balon și un creion $13$ lei, iar o minge și un creion $27$ de lei. Cât costă fiecare?
\end{enumerate}""",
],
solutii=[
r"""a) Metoda falsei ipoteze: dacă toate ar fi găini, ar fi $100$ de picioare; diferența $40$ vine din oi, câte $2$ picioare în plus: $20$ de oi (și $30$ de găini) \textbf{(4p)}.
b) Dacă toate ar fi de 5 lei: $150$ lei; diferența $65$, câte $5$ lei în plus pe bancnotă: $13$ bancnote de 10 lei și $17$ de 5 lei \textbf{(3p)}.""",
r"""a) Mersul invers: $20-9 = 11$; $11\cdot 4 = 44$; $44+7 = 51$; $51:3 = 17$ \textbf{(3p)}.
b) Înainte de „încă 4 lei” din ziua a doua: $14$, deci înainte de ziua a doua avea $28$. Înainte de „încă 4 lei” din prima zi: $32$, deci la început $64$ de lei \textbf{(4p)}.""",
r"""a) Dublăm prima relație: 2 caiete și 6 pixuri costă $44$. Comparând cu a doua: un pix costă $5$ lei, caietul $22-15 = 7$ lei \textbf{(4p)}.
b) Adunând: $2\cdot$(minge+balon+creion) $= 70$, deci toate trei costă $35$. Creionul: $35-30 = 5$, mingea: $35-13 = 22$, balonul: $35-27 = 8$ \textbf{(3p)}.""",
]),

dict(nr=20, sapt=10, tema="Fișă-grilă 1 (12 întrebări)", sursa="testele de evaluare din E (p. 46, 74, 94)",
grila=[
G(r"Ultima cifră a numărului $3^{2026}$ este:", ["1","3","7","9","5"], "9", r"$2026 = 4\cdot 506+2$, ciclul $3,9,7,1$."),
G(r"Câte numere de două cifre au suma cifrelor egală cu $9$?", ["8","9","10","7","18"], "9", r"$18,27,36,45,54,63,72,81,90$."),
G(r"$2^{10}+2^{10}$ este egal cu:", [r"$2^{20}$", r"$4^{10}$", r"$2^{11}$", r"$4^{20}$", r"$2^{100}$"], r"$2^{11}$", r"$2\cdot 2^{10} = 2^{11}$."),
G(r"Restul împărțirii numărului $1+2+3+\dots+100$ la $7$ este:", ["0","1","2","3","4"], "3", r"$5050 = 7\cdot 721+3$."),
G(r"În câte zerouri se termină $1\cdot 2\cdot 3\cdot\ldots\cdot 50$?", ["5","10","11","15","12"], "12", r"$10$ multipli de 5 și $2$ multipli de 25."),
G(r"Cel mai mare număr natural care, împărțit la $9$, dă câtul egal cu restul este:", ["72","81","80","88","90"], "80", r"$n = 10r$, $r\le 8$."),
G(r"Câte numere $\overline{ab}$ verifică $\overline{ab}+\overline{ba} = 132$?", ["5","6","8","7","9"], "7", r"$a+b = 12$: $39,48,57,66,75,84,93$."),
G(r"Într-o curte sunt găini și iepuri: $20$ de capete și $56$ de picioare. Câți iepuri sunt?", ["8","6","10","12","14"], "8", r"Falsa ipoteză: $(56-40):2 = 8$."),
G(r"Suma $2+4+6+\dots+100$ este:", ["2500","2525","5050","2600","2550"], "2550", r"$2(1+2+\dots+50) = 2550$."),
G(r"Cel mai mic număr natural $n$ pentru care $2^n > 1000$ este:", ["8","9","11","10","100"], "10", r"$2^9 = 512$, $2^{10} = 1024$."),
G(r"Câte numere de trei cifre au toate cifrele pare?", ["125","100","80","90","120"], "100", r"$4\cdot 5\cdot 5$ (prima cifră nu poate fi 0)."),
G(r"Un număr mărit cu $7$, apoi dublat, dă $50$. Numărul este:", ["21","25","18","32","43"], "18", r"Mers invers: $50:2-7 = 18$."),
]),

dict(nr=21, sapt=11, tema="Fișă-grilă 2 (12 întrebări)", sursa="testele de evaluare din E (p. 149, 183)",
grila=[
G(r"Ultima cifră a numărului $2^{2027}+3^{2027}$ este:", ["1","3","5","7","9"], "5", r"$8+7 = 15$."),
G(r"Cel mai mic număr natural cu suma cifrelor $30$ este:", ["6699","3999","39999","5799","9993"], "3999", r"Patru cifre (trei cifre dau cel mult 27); prima cât mai mică."),
G(r"Restul împărțirii lui $2^{100}$ la $3$ este:", ["0","2","1","3","4"], "1", r"$2^2 = 4$ dă restul 1, deci orice putere pară dă restul 1."),
G(r"Câte numere de la $1$ la $100$ se divid cu $3$ sau cu $5$?", ["33","53","40","47","50"], "47", r"$33+20-6 = 47$ (cele divizibile cu 15 sunt numărate de două ori)."),
G(r"Care afirmație este adevărată?", [r"$3^{20}<2^{30}$", r"$3^{20}=2^{30}$", r"$2^{30}=4^{20}$", r"$3^{20}=9^{20}$", r"$3^{20}>2^{30}$"], r"$3^{20}>2^{30}$", r"$3^{20} = 9^{10} > 8^{10} = 2^{30}$."),
G(r"În câte zerouri se termină numărul $25^{10}\cdot 8^{7}$?", ["7","10","17","20","21"], "20", r"$5^{20}\cdot 2^{21}$: 20 de perechi $2\cdot 5$."),
G(r"Al $50$-lea termen al șirului $4, 9, 14, 19, \dots$ este:", ["250","249","254","245","200"], "249", r"$4+49\cdot 5$."),
G(r"Un tată are $40$ de ani, fiul $10$. Peste câți ani tatăl va avea dublul vârstei fiului?", ["5","10","15","30","20"], "20", r"Diferența $30$ = vârsta fiului atunci."),
G(r"Suma cifrelor numărului $10^{10}-1$ este:", ["9","10","90","81","100"], "90", r"Zece cifre de 9."),
G(r"Câte numere $\overline{ab}$ sunt egale cu $3\cdot(a+b)$?", ["0","1","2","3","9"], "1", r"$7a = 2b$: doar $27$."),
G(r"Suma a cinci numere impare este întotdeauna:", ["pară", "divizibilă cu 5", "impară", "pătrat perfect", "mai mare decât 25"], "impară", r"Număr impar de termeni impari."),
G(r"Un număr dă restul $4$ la împărțirea cu $6$. Restul împărțirii lui la $3$ este:", ["0","2","3","1","4"], "1", r"$n = 6q+4 = 3(2q+1)+1$."),
]),

dict(nr=22, sapt=11, tema="Probleme în stilul olimpiadei din București (2026)", sursa="L 5.10 (p. 202), I cap. 3.1 (p. 19)",
probleme=[
r"""Numerele $1, 2, 3, \dots, 20$ se scriu într-un tabel cu $4$ linii și $5$ coloane, câte unul în fiecare căsuță.
\begin{enumerate}[a)]
\item Se pot așeza astfel încât toate cele 4 linii să aibă aceeași sumă?
\item Se pot așeza astfel încât toate cele 5 coloane să aibă aceeași sumă?
\end{enumerate}""",
r"""Se consideră numărul $N = 2^{2022}+2^{2025}$.
\begin{enumerate}[a)]
\item Arătați că $N$ este pătrat perfect.
\item Arătați că $N$ se poate scrie ca sumă de două cuburi perfecte nenule.
\item Arătați că $N$ se poate scrie ca sumă de trei pătrate perfecte nenule.
\end{enumerate}""",
r"""\textbf{Din caietul de greșeli.} Alege două probleme din caiet, din teme diferite, și rezolvă-le din nou complet. (Înainte de simularea de 3 ore din weekend.)""",
],
solutii=[
r"""Suma tuturor numerelor este $210$ \textbf{(1p)}.
a) Nu: fiecare linie ar avea suma $210:4$, care nu este număr natural \textbf{(3p)}.
b) Da: fiecare coloană are suma $210:5 = 42$. Exemplu de coloane: $(1,20,2,19)$, $(3,18,4,17)$, $(5,16,6,15)$, $(7,14,8,13)$, $(9,12,10,11)$ \textbf{(3p)}.""",
r"""$N = 2^{2022}(1+2^3) = 9\cdot 2^{2022}$ \textbf{(1p)}.
a) $N = (3\cdot 2^{1011})^2$ \textbf{(2p)}.
b) $9 = 8+1$ și $2^{2022} = (2^{674})^3$, deci $N = (2\cdot 2^{674})^3+(2^{674})^3$ \textbf{(2p)}.
c) $9 = 4+4+1$, deci $N = (2\cdot 2^{1011})^2+(2\cdot 2^{1011})^2+(2^{1011})^2$ \textbf{(2p)}.""",
r"""Corectați după soluțiile fișelor din care provin problemele. După fișă urmează, în weekend, \textbf{simularea de 3 ore} cu subiectul olimpiadei, etapa pe școală, București, 13 februarie 2026 (link în plan). Răspunsuri: P1 Ionel are $25$ de ani; P2 $N = 4\cdot 7^{2026}$; P3 a) da, b) nu (suma $1+\dots+2026$ este impară); P4 b) $1112$.""",
]),
]

"""Verifică PRIN CALCUL pașii de control (controls.py) și că fiecare demonstrație are exact un pas de control."""
import sys; sys.set_int_max_str_digits(100000)
from math import isqrt, factorial
from controls import C
from meta import M, BOSSES
from twins import T
s = lambda n: sum(map(int, str(n)))
sq = lambda n: isqrt(n) ** 2 == n

def exp_of(n, base):  # n = c·base^k cu c nedivizibil prin base → k
    k = 0
    while n % base == 0: n //= base; k += 1
    return k

truth = {
('O',1,1,0): 4*100, ('O',1,1,1): isqrt(4**2*100), ('T',1,1,0): isqrt(10*9*10), ('T',1,1,1): isqrt(9**2*10**4),
('O',1,3,0): exp_of(2**2026+2**2025+2**2024, 2) if (2**2026+2**2025+2**2024)//2**2024 == 7 else -1,
('O',1,3,1): next(m for m in range(2, 50) if all(3**(n+2)*2**n+3**n*2**(n+3) == 17*m**n for n in range(6))),
('T',1,3,0): exp_of(5**2026+5**2025+5**2024, 5) if (5**2026+5**2025+5**2024)//5**2024 == 31 else -1,
('T',1,3,1): next(m for m in range(2, 50) if all(2**(n+3)*5**n+2**n*5**(n+2) == 33*m**n for n in range(6))),
('O',3,1,0): 4**2027 % 10, ('T',3,1,0): 9**2027 % 10,
('O',3,2,0): ({3**(4*n+1) % 10 for n in range(30)} == {3}) and 3, ('T',3,2,0): ({3**(4*n+2) % 10 for n in range(30)} == {9}) and 9,
('O',3,3,0): (3**2026+2028) % 10, ('T',3,3,0): (7**2027+2025) % 10,
('O',9,1,0): 2*sum(range(1, 11)), ('O',9,1,1): 11-(11-3), ('T',9,1,0): 13-8,
('O',9,3,0): 3*sum(range(1, 9)), ('T',9,3,0): 3*sum(range(1, 7)),
('O',10,1,0): sum(range(1, 21)), ('T',10,1,0): sum(range(1, 16))-15-4+(15-4),
('O',11,1,0): (5**2026+2) % 10, ('O',11,1,1): next(k for k in range(1000, 1030) if (3*2**k)**2 == 2**2024+2**2027),
('T',11,1,0): (6**2026+2) % 10, ('T',11,1,1): next(k for k in range(1000, 1030) if (2*3**k)**2 == 3**2024+3**2025),
('O',11,3,0): (factorial(10)+7) % 10, ('O',11,3,1): ({(n*(n+1)*(n+2)*(n+3)*(n+4)) % 10 for n in range(300)} == {0}) and 0,
('T',11,3,0): ({(n*(n+1)*(n+2)*(n+3)*(n+4)+8) % 10 for n in range(300)} == {8}) and 8,
('O',12,1,0): next(k for k in range(1000, 1030) if (2*5**k)**2+(5**k)**2 == 5**2027),
('O',12,1,1): [a for a in range(1, 9) for b in range(1, a) if a**3+b**3 == 9][0],
('T',12,1,0): next(k for k in range(1000, 1030) if (3*10**k)**2+(10**k)**2 == 10**2027),
('T',12,1,1): [a for a in range(1, 9) for b in range(1, a) if a**3+b**3 == 28][0],
('O',12,2,0): [a for a in range(1, 9) for b in range(1, a) if a*a+b*b == 13][0],
('O',12,2,1): next(k for k in range(1000, 1030) if 9*(3**k)**2 == 3**2026),
('T',12,2,0): isqrt(17**3-17**2) if sq(17**3-17**2) else -1,
('T',12,2,1): next(k for k in range(1000, 1030) if 9*(3**k)**2 == 3**2028),
('O',13,3,0): 3*sum(range(1, 10)), ('O',13,3,1): "x₄ = x₁", ('T',13,3,0): "x₄ = x₁",
('O',15,3,0): s(1999)-s(2000), ('T',15,3,0): s(599)-s(600),
('O',16,1,0): s(102) if s(97) == 16 else -1, ('T',16,1,0): s(101) if s(98) == 17 else -1,
('O',18,3,0): sorted({(2+5*k) % 10 for k in range(100)}), ('T',18,3,0): sorted({(3+5*k) % 10 for k in range(100)}),
('O',22,2,0): exp_of(2**2022+2**2025, 2) if (2**2022+2**2025)//2**2022 == 9 else -1,
('O',22,2,1): next(k for k in range(600, 700) if (2*2**k)**3+(2**k)**3 == 2**2022+2**2025),
('O',22,2,2): next(k for k in range(1000, 1030) if 2*(2*2**k)**2+(2**k)**2 == 2**2022+2**2025),
('T',22,2,0): next(k for k in range(1000, 1030) if (3*7**k)**2 == 2*7**2022+7**2023),
('T',22,2,1): max(a for a in range(1, 4) for b in range(1, a+1) for c in range(1, b+1) if a*a+b*b+c*c == 9),
('O',23,2,0): 4545//101 if 4545 % 101 == 0 else -1, ('T',23,2,0): 758758//1001 if 758758 % 1001 == 0 else -1,
('O',23,3,0): (852-258)//99 if (852-258) % 99 == 0 else -1,
('O',26,1,0): ({(3*k+2)**2 % 3 for k in range(100)} == {1}) and 1, ('O',26,1,1): (3**2026+2) % 3,
('T',26,1,0): sorted({n*n % 3 for n in range(300)}),
('O',26,2,0): ({(n-1)**2+n*n+(n+1)**2-3*n*n for n in range(1, 100)} == {2}) and 2,
('T',26,2,0): ({(n-2)**2+n*n+(n+2)**2-3*n*n for n in range(2, 100)} == {8}) and 8,
('O',26,3,0): ({(2*k+1)**2 % 4 for k in range(100)} == {1}) and 1, ('O',26,3,1): 2027 % 4,
('O',26,3,2): ({(a*a+b*b) % 4 for a in range(1, 99, 2) for b in range(1, 99, 2)} == {2}) and 2,
('T',26,3,0): sorted({(a*a+b*b) % 4 for a in range(60) for b in range(60)}),
('T',26,3,1): ({(a*a+b*b+c*c) % 4 for a in range(1, 41, 2) for b in range(1, 41, 2) for c in range(1, 41, 2)} == {3}) and 3,
('B','np',4,0): sum(range(2, 11)),
('B','buc',2,0): 4,   # N = 7^2026 + 7^2026·3 (barem oficial) = 4·7^2026
('B','buc',2,1): next(k for k in range(2000, 2030) if 28*7**k == 4*7**2026),
('B','buc',4,0): sorted(100*a+10*b+c for a in range(1, 10) for b in range(10) for c in range(1, 10) if sq(10*a+b) and sq(10*c+a-1)),
('B','sect',3,0): s(200) if s(196) == 16 else -1,
}
bad = 0
for k, part in C.items():
    want = truth.get(k)
    got = part['v']
    if want is None or got != want or want is False:
        bad += 1; print('MISMATCH', k, 'în controls.py:', got, 'calculat:', want)
# acoperire: fiecare demonstrație are exact un pas de control, și niciun pas de control nu e în plus
need = set()
for (nr, i), (h, parts) in M.items():
    need |= {('O', nr, i, k) for k in range(sum(p['t'] == 'proof' for p in parts))}
for (nr, i), (st, parts, sol) in T.items():
    need |= {('T', nr, i, k) for k in range(sum(p['t'] == 'proof' for p in parts))}
for b in BOSSES:
    for i, (h, parts) in enumerate(b['meta'], 1):
        need |= {('B', b['id'], i, k) for k in range(sum(p['t'] == 'proof' for p in parts))}
miss, extra = need - set(C), set(C) - need
if miss or extra: bad += 1; print('lipsă:', sorted(miss, key=str), 'în plus:', sorted(extra, key=str))
print('controale', len(C), 'demonstrații', len(need), 'mismatch', bad)
sys.exit(1 if bad else 0)

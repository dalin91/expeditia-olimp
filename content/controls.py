# Etapa 3: PASUL DE CONTROL pentru fiecare demonstrație („arătați că…”).
# Robert scrie demonstrația pe foaie, apoi introduce aici rezultatul-cheie al raționamentului (nu concluzia,
# care s-ar putea ghici). Serverul îl verifică: corect → 1★ imediat; restul stelelor le dă părintele după poza foii.
# Cheie: (sursă, fișă/stație, problemă, k) — sursă 'O' = problema originală, 'T' = geamăna, 'B' = stația finală;
# k = a câta demonstrație din problemă (0, 1, 2…), în ordinea punctelor.
# Fiecare valoare este verificată PRIN CALCUL în verify_controls.py.
from meta import N, S, MC

X4 = ["x₄ = x₁", "x₄ = x₂", "x₄ = x₃", "x₄ = x₁ + 1"]

C = {
# ---- Fișa 1
('O',1,1,0): N("Pasul de control: cât este x·y?", 400),
('O',1,1,1): N("Pasul de control: pentru n = 1, xⁿ⁺¹·yⁿ este pătratul cărui număr?", 40),
('T',1,1,0): N("Pasul de control: 10·x·y este pătratul cărui număr?", 30),
('T',1,1,1): N("Pasul de control: pentru n = 2, xⁿ·y²ⁿ este pătratul cărui număr?", 900),
('O',1,3,0): N("Pasul de control: A = 7·2ᵏ. Cât este k?", 2024),
('O',1,3,1): N("Pasul de control: B = 17·mⁿ. Cât este m?", 6),
('T',1,3,0): N("Pasul de control: A = 31·5ᵏ. Cât este k?", 2024),
('T',1,3,1): N("Pasul de control: B = 33·mⁿ. Cât este m?", 10),
# ---- Fișa 3
('O',3,1,0): N("Pasul de control: cu ce cifră se termină 4²⁰²⁷?", 4),
('T',3,1,0): N("Pasul de control: cu ce cifră se termină 9²⁰²⁷?", 9),
('O',3,2,0): N("Pasul de control: cu ce cifră se termină 3⁴ⁿ⁺¹ (oricare ar fi n)?", 3),
('T',3,2,0): N("Pasul de control: cu ce cifră se termină 3⁴ⁿ⁺² (oricare ar fi n)?", 9),
('O',3,3,0): N("Pasul de control: cu ce cifră se termină a?", 7),
('T',3,3,0): N("Pasul de control: cu ce cifră se termină 7²⁰²⁷ + 2025?", 8),
# ---- Fișa 9
('O',9,1,0): N("Pasul de control: cât este suma tuturor celor 10 sume de vecini?", 110),
('O',9,1,1): N("Pasul de control: dacă toate sumele de vecini ar fi 11 și primul număr ar fi 3, care ar fi al treilea număr?", 3),
('T',9,1,0): N("Pasul de control: dacă toate sumele de vecini ar fi 13, ce număr ar urma după 5 și 8?", 5),
('O',9,3,0): N("Pasul de control: cât este suma tuturor celor 8 sume de triplete?", 108),
('T',9,3,0): N("Pasul de control: cât este suma tuturor celor 6 sume de triplete?", 63),
# ---- Fișa 10
('O',10,1,0): N("Pasul de control: cât este suma numerelor de pe tablă la început?", 210),
('T',10,1,0): N("Pasul de control: dacă la primul pas ștergem 15 și 4, cât devine suma numerelor de pe tablă?", 112),
# ---- Fișa 11
('O',11,1,0): N("Pasul de control: cu ce cifră se termină 5²⁰²⁶ + 2?", 7),
('O',11,1,1): N("Pasul de control: 2²⁰²⁴ + 2²⁰²⁷ = (3·2ᵏ)². Cât este k?", 1012),
('T',11,1,0): N("Pasul de control: cu ce cifră se termină 6²⁰²⁶ + 2?", 8),
('T',11,1,1): N("Pasul de control: 3²⁰²⁴ + 3²⁰²⁵ = (2·3ᵏ)². Cât este k?", 1012),
('O',11,3,0): N("Pasul de control: cu ce cifră se termină 1·2·…·10 + 7?", 7),
('O',11,3,1): N("Pasul de control: cu ce cifră se termină produsul a cinci numere naturale consecutive?", 0),
('T',11,3,0): N("Pasul de control: cu ce cifră se termină produsul a cinci numere consecutive, adunat cu 8?", 8),
# ---- Fișa 12
('O',12,1,0): N("Pasul de control: 5²⁰²⁷ = (2·5ᵏ)² + (5ᵏ)². Cât este k?", 1013),
('O',12,1,1): N("Pasul de control: 9 = a³ + b³, cu a > b ≥ 1. Cât este a?", 2),
('T',12,1,0): N("Pasul de control: 10²⁰²⁷ = (3·10ᵏ)² + (10ᵏ)². Cât este k?", 1013),
('T',12,1,1): N("Pasul de control: 28 = a³ + b³, cu a > b ≥ 1. Cât este a?", 3),
('O',12,2,0): N("Pasul de control: 13 = a² + b², cu a > b ≥ 1. Cât este a?", 3),
('O',12,2,1): N("Pasul de control: 3²⁰²⁶ = 9·(3ᵏ)². Cât este k?", 1012),
('T',12,2,0): N("Pasul de control: pentru n = 1, 17³ = x² + 17². Cât este x?", 68),
('T',12,2,1): N("Pasul de control: 3²⁰²⁸ = 9·(3ᵏ)². Cât este k?", 1013),
# ---- Fișa 13
('O',13,3,0): N("Pasul de control: cât este suma tuturor celor 9 sume de triplete?", 135),
('O',13,3,1): MC("Pasul de control: dacă x₁+x₂+x₃ = x₂+x₃+x₄, ce rezultă?", X4, "x₄ = x₁"),
('T',13,3,0): MC("Pasul de control: dacă toate tripletele au aceeași sumă, ce rezultă?", X4, "x₄ = x₁"),
# ---- Fișa 15
('O',15,3,0): N("Pasul de control: cât este s(1999) − s(2000)?", 26),
('T',15,3,0): N("Pasul de control: cât este s(599) − s(600)?", 17),
# ---- Fișa 16
('O',16,1,0): N("Pasul de control: s(97) = 16. Cât este s(102)?", 3),
('T',16,1,0): N("Pasul de control: s(98) = 17. Cât este s(101)?", 2),
# ---- Fișa 18
('O',18,3,0): S("Pasul de control: în ce cifre se pot termina termenii șirului?", [2, 7]),
('T',18,3,0): S("Pasul de control: în ce cifre se pot termina termenii șirului?", [3, 8]),
# ---- Fișa 22
('O',22,2,0): N("Pasul de control: N = 9·2ᵏ. Cât este k?", 2022),
('O',22,2,1): N("Pasul de control: N = (2·2ᵏ)³ + (2ᵏ)³. Cât este k?", 674),
('O',22,2,2): N("Pasul de control: N = (2·2ᵏ)² + (2·2ᵏ)² + (2ᵏ)². Cât este k?", 1011),
('T',22,2,0): N("Pasul de control: N = (3·7ᵏ)². Cât este k?", 1011),
('T',22,2,1): N("Pasul de control: 9 = a² + b² + c², cu a ≥ b ≥ c ≥ 1. Cât este a?", 2),
# ---- Fișa 23
('O',23,2,0): N("Pasul de control: cât este 4545 : 101?", 45),
('T',23,2,0): N("Pasul de control: cât este 758758 : 1001?", 758),
('O',23,3,0): N("Pasul de control: cât este (852 − 258) : 99?", 6),
# ---- Fișa 26
('O',26,1,0): N("Pasul de control: ce rest dă (3k+2)² la împărțirea cu 3?", 1),
('O',26,1,1): N("Pasul de control: ce rest dă 3²⁰²⁶ + 2 la împărțirea cu 3?", 2),
('T',26,1,0): S("Pasul de control: ce resturi poate da un pătrat perfect la împărțirea cu 3?", [0, 1]),
('O',26,2,0): N("Pasul de control: (n−1)² + n² + (n+1)² = 3n² + c. Cât este c?", 2),
('T',26,2,0): N("Pasul de control: (n−2)² + n² + (n+2)² = 3n² + c. Cât este c?", 8),
('O',26,3,0): N("Pasul de control: ce rest dă (2k+1)² la împărțirea cu 4?", 1),
('O',26,3,1): N("Pasul de control: ce rest dă 2027 la împărțirea cu 4?", 3),
('O',26,3,2): N("Pasul de control: ce rest dă suma pătratelor a două numere impare la împărțirea cu 4?", 2),
('T',26,3,0): S("Pasul de control: ce resturi poate da a² + b² la împărțirea cu 4?", [0, 1, 2]),
('T',26,3,1): N("Pasul de control: ce rest dă suma pătratelor a trei numere impare la împărțirea cu 4?", 3),
# ---- Stații finale (subiecte reale)
('B','np',4,0): N("Pasul de control: fără numărul 1, celelalte 9 numere formează 3 triplete vecine disjuncte. Cât este suma lor totală?", 54),
('B','buc',2,0): N("Pasul de control: N = m·7²⁰²⁶. Cât este m?", 4),
('B','buc',2,1): N("Pasul de control: N = 28·7ᵏ. Cât este k?", 2025),
('B','buc',4,0): S("Răspunsul de la a): numerele abc", [258, 642]),
('B','sect',3,0): N("Pasul de control: s(196) = 16. Cât este s(200)?", 2),
}

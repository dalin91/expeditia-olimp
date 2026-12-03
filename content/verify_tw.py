import sys; sys.set_int_max_str_digits(100000)
from math import factorial, isqrt
from itertools import permutations
from twins import T
s=lambda n:sum(map(int,str(n))); rev=lambda n:int(str(n)[::-1])
z=lambda n:(lambda t:len(t)-len(t.rstrip('0')))(str(n))
isp=lambda p:p>1 and all(p%i for i in range(2,isqrt(p)+1))
sq=lambda n:isqrt(n)**2==n
truth={
(1,1):[(3**21+3**20+3**19)//(13*3**17), sum(range(2,41,2))//42],
(1,2):[sum((-k if k%4==0 else k) for k in range(1,101)), [n for n in range(200) if n*(n+1)//2==1830][0]],
(1,3):[(5**2026+5**2025+5**2024)//(31*5**2023)],
(2,1):['>' if 3**300>5**200 else '<','<' if 31**10<2**51 else '>','c < a < b' if 5**20<2**60<3**40 else '?'],
(2,2):['<' if 3**50+3**51+3**52<3**54 else '>','<' if sum(3**k for k in range(50))<3**50 else '>'],
(2,3):[len([n for n in range(50) if 3**20<9**n<27**15]), min(n for n in range(50) if 3**n>10**6)],
(3,1):[3**2027%10,(7**2026+2**2027+9**2028)%10],
(3,2):[sum(2**k for k in range(2027))%10],
(3,3):[[x for x in range(10) if (3**2026+x**2026)%10==0]],
(4,1):[z(factorial(75)), z(eval('*'.join(map(str,range(50,126)))))],
(4,2):['%02d'%(76**2026%100),'%02d'%((5**2027*2**2026+3**4)%100), int(str(2**12*5**10*7).rstrip('0')[-1])],
(4,3):[len(str(2**40*5**36)),len(str(8**10*5**33)),s(10**30-2)],
(5,1):[[n for n in range(10,100) if n%10 and n//10<n%10 and n+rev(n)==143]],
(5,2):[[n for n in range(100,1000) if n==22*s(n)]],
(5,3):[[n for n in range(10,100) if n==3*(n//10)*(n%10)],[n for n in range(10,100) if n==(n//10)*(n%10)+2*(n//10)+n%10]],
(6,1):[len([n for n in range(10,100) if n%10 and n-rev(n)>0 and sq(n-rev(n))])],
(6,2):[x for n in range(10,100) if n%10 and n-rev(n)==45 and n+7==2*(rev(n)+7) for x in (n,rev(n))],
(6,3):[len([n for n in range(10,100) if n%10 and n-rev(n)>0 and (n-rev(n)) in [2**k for k in range(12)]])],
(7,1):[sum(n for n in range(1,500) if n//9==n%9)],
(7,2):[x for b in range(8,200) for a in [6*b+7] if a+b+13==160 for x in (a,b)],
(7,3):[[n for n in range(10,100) if n//s(n)==6 and n%s(n)==4]],
(8,1):[[n for n in range(1000,10000) if n//(n//100)==103 and n%(n//100)==24][0]],
(8,2):[[n for n in range(100,1000) if n%10 and n//rev(n)==8]],
(8,3):(lambda L:[len(L),min(a for a,b in L)])([(a,b) for a in range(500) for b in range(500) if a-b==24 and a//11==b//7 and a%11==b%7]),
(9,1):[2*78//12],
(9,3):[], (10,1):['pară' if sum(range(1,16))%2==0 else 'impară'],
(10,2):['nu','nu' if sum(range(1,9))>35 else 'da','da' if sum(range(8))<=35 else 'nu'],
(10,3):['da' if 78%6==0 else 'nu','da' if 78%2==0 else 'nu','nu' if (78-15)%6 else 'da'],
(11,1):[], (11,2):[sum(range(1,80,2)), isqrt(1764)],
(11,3):[sorted({(k*k)%10 for k in range(10)})],
(12,3):[[n for n in range(1,300) if n%5==(n//5)**2]],
(13,1):[z(factorial(1000)),(2027**2026+2026**2027)%10],
(13,2):[[n for n in range(100,1000) if all(int(d)%2 for d in str(n)) and n==eval('*'.join(str(n)))+112]],
(13,3):[3*28//7],
(15,1):[min(n for n in range(10**6) if s(n)==40), len([n for n in range(100,1000) if s(n)==6])],
(15,2):[[n for n in range(300) if n+s(n)==200],[n for n in range(3000) if n+s(n)==2026]],
(15,3):[min(n for n in range(10**5) if s(n)-s(n+1)==26)],
(16,1):[len([n for n in range(10,100) if s(n+3)==s(n)-6])],
(16,2):(lambda L:[len(L),max(L)])([n for n in range(100,1000) if n//23==n%23]),
(17,1):[5+99*7,'da' if (2026-5)%7==0 else 'nu',sum(5+7*k for k in range(40))],
(17,2):(lambda st:[len(st),int(st[999])])(''.join(str(i) for i in range(1,1000))),
(17,3):[next(k for k in range(1,100) if k*(k+1)//2>=1000), sum(range(46,56))],
(18,1):[[x for x in range(60) if 41+x==2*(11+x)][0],[y for y in range(11) if 41-y==4*(11-y)][0],[x for x in range(60) if 41+x==3*(11+x)][0]],
(18,2):[x for a in range(1,10) for b in range(10) if 10*a+b>20 and 10*a+b+a==3*(b+a) for x in (10*a+b,b)],
(18,3):['da',(2028-3)//5+1],
(19,1):[[r for g in range(41) for r in range(41) if g+r==40 and 2*g+4*r==110][0],[c for d in range(26) for c in range(26) if d+c==25 and 10*d+50*c==610][0]],
(19,2):[[n for n in range(100) if (4*n+6)%2==0 and (4*n+6)//2-5==18][0],48],
(19,3):[x for c in range(30) for p in range(30) if 2*c+3*p==31 and 3*c+5*p==49 for x in (c,p)]+[7,10,13],
(22,1):['nu' if 171%2 else 'da','da' if 171%9==0 else 'nu'],
(22,2):[(2*7**2022+7**2023)//7**2022],
(23,1):(lambda L:[len(L),max(L)])([n for n in range(5000,6000) if str(n)[2]=='2' and n%12==0]),
(23,2):[min(n for n in range(202700,202800) if n%36==0)],
(23,3):[[n for n in range(100,1000) if n%10 and n-rev(n)==396 and s(n)==15]],
(24,1):[sum(1 for d in range(1,3601) if 3600%d==0), min(n for n in range(1,500) if sum(1 for d in range(1,n+1) if n%d==0)==8)],
(24,2):[[p for p in range(2,5000) if isp(p) and isp(p+2) and isp(p+4)]],
(24,3):[[n for n in range(200) if (2*n+11)%(n+2)==0]],
(25,1):[(2033*2034+2035)%7,pow(3,2026,7)],
(25,2):[(4*4)%7,(16+20)%7],
(25,3):(lambda L:[L[0],len([n for n in L if 100<=n<=999])])([n for n in range(1,2000) if n%5==4 and n%6==5 and n%8==7]),
(26,1):[(3**2026+5)%3], (26,2):[(3*7**2+8)%3], (26,3):[2023%4],
(28,1):[90,60] if 90-15==60+15 and 60*3==90*2 else ['x'],
(28,2):['>' if 2026/2025>2027/2026 else '<',[n for n in range(100) if (n+7)%(n+1)==0]],
(28,3):[60] if 60/4+ (60*3/4)/3 +30==60 else ['x'],
}
bad=0
for k,(st,parts,sol) in T.items():
    auto=[p for p in parts if p['t'] in ('num','set','yn','cmp','mc','str')]
    exp=truth.get(k)
    if exp is None: print('no truth',k); continue
    got=[p['v'][0] if p['t']=='str' else p['v'] for p in auto]
    exp=[sorted(e) if isinstance(e,list) else e for e in exp]
    if got!=exp: bad+=1; print('MISMATCH',k,got,exp)
# extra checks
assert not any(isqrt(t)**2==t for t in [(n-2)**2+n**2+(n+2)**2 for n in range(2,5000)])
assert not any(a*a+b*b==2023 for a in range(50) for b in range(50))
assert 30**2+20**2==1300 and 4**2+1==17
assert (6**2026+2)%10==8 and 3**2024+3**2025==(2*3**1012)**2
assert all((n*(n+1)*(n+2)*(n+3)*(n+4)+8)%10==8 for n in range(200))
c=(1,4,5,2,3,6); assert max(c[i]+c[(i+1)%6]+c[(i+2)%6] for i in range(6))==11
assert sorted(sum(r) for r in [(1,2,9),(3,4,8),(5,6,7)])==[12,15,18]
assert (2*7**2022+7**2023)==(3*7**1011)**2==(2*7**674)**3+(7**674)**3
assert 10**2027==(3*10**1013)**2+(10**1013)**2
assert all(28*27**n==(3*3**n)**3+(3**n)**3 for n in range(8))
assert all(17**(2*n+1)==(4*17**n)**2+(17**n)**2 for n in range(8)) and 3**2028==2*(2*3**1013)**2+(3**1013)**2
assert all((3**(4*n+2)+1)%10==0 for n in range(30)) and (6**2026+9**2027)%5==0 and (7**2027+2025)%10==8
assert all((2**(n+3)*5**n+2**n*5**(n+2))%33==0 for n in range(20)) and (5**2026+5**2025+5**2024)%31==0
# punctele c) adăugate în etapa 2 la gemenele (22,2) și (26,3)
assert 2*7**2022+7**2023==2*(2*7**1011)**2+(7**1011)**2
assert all(x*x%4 in (0,1) for x in range(1000))
assert not any(isqrt(a*a+b*b+c*c)**2==a*a+b*b+c*c for a in range(1,80,2) for b in range(1,80,2) for c in range(1,80,2))
print('twins',len(T),'mismatch',bad)

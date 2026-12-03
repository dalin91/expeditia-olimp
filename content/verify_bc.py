import sys; sys.set_int_max_str_digits(100000); sys.path.insert(0,'.')
from math import isqrt
s=lambda n:sum(map(int,str(n)))
rev=lambda n:int(str(n)[::-1])
ok=[]
def A(c,m): ok.append(c); print(('OK  ' if c else 'FAIL'),m)
A(min(n for n in range(10**6) if s(n)==50)==599999,'F15P1a')
A(len([n for n in range(100,1000) if s(n)==5])==15,'F15P1b')
A([n for n in range(200) if n+s(n)==100]==[86] and [n for n in range(3000) if n+s(n)==2027]==[1999,2017],'F15P2')
A(not any(s(n)==s(n+1) for n in range(10**5)),'F15P3a')
A(min(n for n in range(10**5) if s(n)-s(n+1)==17)==99,'F15P3b')
A(not any(s(n)==s(n+5) for n in range(10**5)),'F16P1a')
A(len([n for n in range(10,100) if s(n+5)==s(n)-4])==40,'F16P1b')
L=[n for n in range(100,1000) if n//37==n%37]; A(len(L)==24 and max(L)==988,'F16P2')
t=[3+7*k for k in range(1000)]; A(t[99]==696 and 2026 in t and t.index(2026)+1==290 and sum(t[:50])==8725,'F17P1')
st=''.join(str(i) for i in range(1,2027)); A(len(st)==6997 and st[2025]=='7','F17P2')
g=1;c=0
while c+g<2026: c+=g; g+=1
A(g==64 and sum(range(191,211))==4010 and 19*20//2==190,'F17P3')
A([x for x in range(50) if 37+x==3*(9+x)]==[5] and [y for y in range(9) if 37-y==5*(9-y)]==[2] and [x for x in range(50) if 37+x==2*(9+x)]==[19],'F18P1')
A([(10*a+b,a) for a in range(1,10) for b in range(10) if 10*a+2*b==5*(a+b)]==[(35,3)],'F18P2')
t=[2+5*k for k in range(1000)]; A(t.index(2027)+1==406 and not any(isqrt(x)**2==x for x in t),'F18P3')
A([(g,o) for g in range(51) for o in range(51) if g+o==50 and 2*g+4*o==140]==[(30,20)],'F19P1a')
A([(a,b) for a in range(31) for b in range(31) if a+b==30 and 5*a+10*b==215]==[(17,13)],'F19P1b')
A([n for n in range(100) if (3*n-7)%4==0 and (3*n-7)//4+9==20]==[17],'F19P2a')
def ana(x):
    x=x-(x/2+4); x=x-(x/2+4); return x
A(ana(64)==10,'F19P2b')
A([(c,p) for c in range(30) for p in range(30) if c+3*p==22 and 2*c+5*p==39]==[(7,5)],'F19P3a')
A([(m,b,c) for m in range(40) for b in range(40) for c in range(40) if m+b==30 and b+c==13 and m+c==27]==[(22,8,5)],'F19P3b')
# grids
import data_b
from math import factorial
def zeros(n): t=str(n); return len(t)-len(t.rstrip('0'))
truth20=[str(3**2026%10),'9',r'$2^{11}$',str(5050%7),str(zeros(factorial(50))),str(max(n for n in range(200) if n//9==n%9)),
 str(len([n for n in range(10,100) if n%10 and n+rev(n)==132])),'8',str(sum(range(2,101,2))),'10',
 str(len([n for n in range(100,1000) if all(int(d)%2==0 for d in str(n))])),str(50//2-7)]
f20=[f for f in data_b.FISE_B if f['nr']==20][0]
for (q,o,(L,w)),tr in zip(f20['grila'],truth20): A(o["ABCDE".index(L)]==tr,'G1 '+tr)
truth21=[str((2**2027+3**2027)%10),str(min(n for n in range(10**5) if s(n)==30)),str(2**100%3),
 str(len([n for n in range(1,101) if n%3==0 or n%5==0])),r'$3^{20}>2^{30}$',str(zeros(25**10*8**7)),str(4+49*5),'20',str(s(10**10-1)),
 str(len([n for n in range(10,100) if n==3*s(n)])),'impară','1']
A(3**20>2**30,'3^20>2^30')
f21=[f for f in data_b.FISE_B if f['nr']==21][0]
for (q,o,(L,w)),tr in zip(f21['grila'],truth21): A(o["ABCDE".index(L)]==tr,'G2 '+tr)
A(len(set(len(o) for q,o,_ in f20['grila']+f21['grila']))==1,'5 options each')
A(all(len(set(o))==5 for q,o,_ in f20['grila']+f21['grila']),'distinct options')
cols=[(1,20,2,19),(3,18,4,17),(5,16,6,15),(7,14,8,13),(9,12,10,11)]
A(sorted(sum(cols,()))==list(range(1,21)) and all(sum(c)==42 for c in cols),'F22P1')
N=2**2022+2**2025; A(N==(3*2**1011)**2 and N==(2*2**674)**3+(2**674)**3 and N==2*(2*2**1011)**2+(2**1011)**2,'F22P2')
# C
A([n for n in range(7000,8000) if str(n)[0]=='7' and str(n)[2]=='3' and n%15==0]==[7035,7230,7335,7530,7635,7830,7935],'F23P1')
A(min(n for n in range(202600,202700) if n%45==0)==202635,'F23P2a')
A([n for n in range(100,1000) if n%10 and n-rev(n)==495 and s(n)==18]==[792,873,954],'F23P3b')
def nd(n): return sum(1 for d in range(1,n+1) if n%d==0)
A(nd(2025)==15 and min(n for n in range(1,1000) if nd(n)==6)==12,'F24P1')
isp=lambda p:p>1 and all(p%i for i in range(2,isqrt(p)+1))
A([p for p in range(2,10000) if isp(p) and isp(p+10) and isp(p+20)]==[3],'F24P2')
A([n for n in range(100) if (3*n+7)%(n+1)==0]==[0,1,3],'F24P3a')
A([(a,b) for a in range(32) for b in range(32) if isp(a) and isp(b) and 3*a+5*b==31]==[(2,5),(7,2)],'F24P3b')
A((2026*2027*2028+15)%7==5 and pow(2,2026,7)==2,'F25P1')
A(all((n*n)%9==7 and (n*n+3*n)%9==4 for n in range(5,500,9)),'F25P2')
L=[n for n in range(1,1000) if n%4==3 and n%5==4 and n%6==5]; A(L[0]==59 and len([n for n in L if n>=100])==15,'F25P3')
A((3**2026+2)%3==2 and (3**2026+2)%10==1,'F26P1b')
A(not any(isqrt(x)**2==x for x in [(n-1)**2+n**2+(n+1)**2 for n in range(1,10000)]),'F26P2')
A(not any(a*a+b*b==2027 for a in range(50) for b in range(50)) and 2027%4==3,'F26P3b')
# F27 official answers checks
A(2024//14==144 and 2024%14==8,'OJM P2')
A([p for p in range(100,1000) if s(p)%7==0 and s(p+4)%7==0]==[399,498,597,696],'OJM P3b')
A(not any(s(n)%6==0 and s(n+4)%6==0 for n in range(100,1000)),'OJM P3a')
A([x for x in range(1,14) if 16*x==91+3*x]==[7] and [x for x in range(1,14) if (91+3*x)%4==0]==[3,7,11],'OJM P4 necessary cond')
# F28
A([(a,b) for b in range(1,500) for a in [3*b/4] if b-10==a+10]==[(60.0,80)],'F28P1')
A(2025/2026<2026/2027 and [n for n in range(100) if (n+5)%(n+1)==0]==[0,1,3],'F28P2')
A(72*(1/3)+(72*2/3)/2+24==72,'F28P3')
print('ALL OK' if all(ok) else 'SOME FAIL')

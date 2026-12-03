import sys; sys.set_int_max_str_digits(100000)
from math import factorial, isqrt
s=lambda n:sum(map(int,str(n)))
rev=lambda n:int(str(n)[::-1])
def z(n):
    t=str(n);return len(t)-len(t.rstrip('0'))
sq=lambda n:isqrt(n)**2==n
ok=[]
def A(c,msg): ok.append(c); print(('OK  ' if c else 'FAIL'),msg)
# F1
A((2**31+2**30+2**29)//(7*2**27)==4 and sum(range(1,100,2))//25==100,'F1P1 x=4,y=100')
A(all(sq(4**(n+1)*100**n) for n in range(6)),'F1P1c')
S=sum((k if k%3 else -k) for k in range(1,100)); A(S==1584,'F1P2a 1584 %d'%S)
A([n for n in range(200) if n*(n+1)//2==1953]==[62],'F1P2b 62')
A((2**2026+2**2025+2**2024)%7==0 and all((3**(n+2)*2**n+3**n*2**(n+3))%17==0 for n in range(20)),'F1P3')
# F2
A(2**300<3**200 and 63**12<17**18,'F2P1ab'); A(2**100<5**50<3**75,'F2P1c a<c<b')
A(2**100+2**101+2**102<2**103 and sum(2**k for k in range(100))==2**100-1,'F2P2')
A([n for n in range(40) if 2**30<8**n<4**25]==list(range(11,17)),'F2P3a 6')
A(min(n for n in range(100) if 2**n>10**6)==20,'F2P3b 20')
# F3
A(7**2026%10==9 and (2**2026+3**2027+8**2028)%10==7 and (4**2027+9**2026)%5==0,'F3P1')
A(sum(3**k for k in range(2027))%10==3,'F3P2a 3'); A(all((2**(4*n+1)+3**(4*n+1))%5==0 for n in range(20)),'F3P2b')
A((3**2026+2028)%10==7,'F3P3a ends 7'); A([x for x in range(10) if (2**2026+x**2026)%10==0]==[4,6],'F3P3b 4,6')
# F4
A(z(factorial(100))==24,'F4P1a 24'); p=1
for k in range(25,101): p*=k
A(z(p)==20,'F4P1b 20')
A(5**2026%100==25 and (2**2026*5**2025+7**4)%100==1,'F4P2ab'); v=2**10*5**8*3; A(int(str(v).rstrip('0')[-1])==2,'F4P2c 2')
A(len(str(2**30*5**27))==28 and len(str(4**15*5**32))==32 and s(10**25-1)==225,'F4P3')
# F5
A([n for n in range(10,100) if n%10 and n//10>n%10 and n+rev(n)==121]==[65,74,83,92],'F5P1')
A([n for n in range(100,1000) if n==26*s(n)]==[234,468],'F5P2')
A([n for n in range(10,100) if n==2*(n//10)*(n%10)]==[36],'F5P3a')
A([n for n in range(10,100) if n==(n//10)*(n%10)+n//10+n%10]==list(range(19,100,10)),'F5P3b')
# F6
A([n for n in range(10,100) if n%10 and sq(n+rev(n))]==[29,38,47,56,65,74,83,92],'F6P1')
sol=[(n,rev(n),x) for n in range(10,100) if n%10 and n-rev(n)==54 for x in range(0,100) if n+x==3*(rev(n)+x)]
A(sol==[(71,17,10)],'F6P2 %s'%sol)
A(len([n for n in range(10,100) if n%10 and n-rev(n)>0 and (n-rev(n)) in [3**k for k in range(10)]])==14,'F6P3 14')
# F7
A(sum(n for n in range(1,1000) if n//13==n%13)==1092,'F7P1')
A([(a,b) for b in range(13,300) for a in [5*b+12] if a+b+5+12==221]==[(172,32)],'F7P2')
A([n for n in range(10,100) if n//s(n)==4 and n%s(n)==3]==[23,35,47,59],'F7P3')
# F8
A([n for n in range(1000,10000) if n//(n//100)==104 and n%(n//100)==19]==[2099],'F8P1')
A([n for n in range(100,1000) if n%10 and n//rev(n)==7]==[801,911,921],'F8P2')
pairs=[(a,b) for a in range(1000) for b in range(1000) if a-b==30 and a//9==b//7 and a%9==b%7]
A(pairs==[(135+r,105+r) for r in range(7)],'F8P3')
# F9
c=(1,5,6,2,7,3,4,8); A(max(c[i]+c[(i+1)%8]+c[(i+2)%8] for i in range(8))==15,'F9P3b')
A(sorted(sum(r) for r in [(1,5,8),(2,6,7),(3,4,9)])==[14,15,16],'F9P2a')
# F10
A(sum(range(9))+14==50 and len(set(list(range(9))+[14]))==10,'F10P2c')
A(sorted(a+b for a,b in [(1,8),(3,7),(5,6),(2,10),(4,9)])==[9,10,11,12,13],'F10P3c')
# F11
A((5**2026+2)%10==7 and 2**2024+2**2027==(3*2**1012)**2,'F11P1')
A(sum(range(1,100,2))==2500 and 45*45==2025,'F11P2')
A((factorial(10)+7)%10==7 and all((n*(n+1)*(n+2)*(n+3)*(n+4)+3)%10==3 for n in range(100)),'F11P3')
# F12
A(45**2+1==2026 and 5**2027==(2*5**1013)**2+(5**1013)**2,'F12P1ab')
A(all(9*8**n==(2*2**n)**3+(2**n)**3 for n in range(10)),'F12P1c')
A(all(13**(2*n+1)==(3*13**n)**2+(2*13**n)**2 for n in range(10)) and 3**2026==2*(2*3**1012)**2+(3**1012)**2,'F12P2')
A([n for n in range(1,500) if n%7==(n//7)**2]==[8,18],'F12P3')
# F13
A(z(factorial(2026))==505,'F13P1a 505'); A((2026**2026+2027**2027)%10==9,'F13P1b 9')
odd=[n for n in range(100,1000) if all(int(d)%2 for d in str(n))]
A([n for n in odd if n==eval('*'.join(str(n)))+120]==[135],'F13P2 135')
# F14 NP answers
A(sum(range(1,65))==2080,'NP gauss')
c=(1,4,9,5,3,7,8,2,6,10);A(max(c[i]+c[(i+1)%10]+c[(i+2)%10] for i in range(10))==18,'NP P4b example')
print('ALL OK' if all(ok) else 'SOME FAIL')

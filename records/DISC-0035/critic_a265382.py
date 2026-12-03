# Critic 獨立重算 A265382（不 import 專案任何程式）。用 Python int 位元運算模擬 Rule 158。
import re
raw=open('/home/user/project-discovery/data/oeis/oeisdata/seq/A265/A265382.seq').read()
data=[]
for l in raw.splitlines():
    if l.startswith(('%S','%T','%U')): data+= [int(x) for x in l.split(' ',2)[2].split(',') if x]
print('DATA len',len(data))
RULE=158
N=700
rows=[]; row=[1]
rows.append(row)
for n in range(1,N+1):
    p=[0,0]+row+[0,0]
    row=[(RULE>>(4*p[i]+2*p[i+1]+p[i+2]))&1 for i in range(len(p)-2)]
    rows.append(row)
assert all(len(r)==2*n+1 for n,r in enumerate(rows))
tot=[];s=0
for r in rows: s+=sum(r); tot.append(s)
print('sim matches DATA:',tot[:len(data)]==data)
# row shape theorem
bad=0
for n,r in enumerate(rows):
    st=''.join(map(str,r))
    if n==0: exp='1'
    elif n%2: exp='111'+'0011'*((n-1)//2)
    else:
        m=n//2; exp='111'+'0111'*(m-1)+'01'
    if st!=exp: bad+=1
print('row shape violations 0..%d:'%N,bad)
# closed form (exact via integers)
bad=0
for n in range(N+1):
    num=10*n*n+2*(-1)**n*n+34*n-3*(-1)**n+19
    if num%16 or num//16!=tot[n]: bad+=1
print('closed form violations',bad)
a=tot
def chk(coefs,start):
    k=len(coefs); return [n for n in range(start,N+1) if a[n]!=sum(c*a[n-1-i] for i,c in enumerate(coefs))]
for name,co,st in [('printed order4',[2,-2,-1,1],5),('printed order4 from n=4',[2,-2,-1,1],4),('correct order5',[1,2,-2,-1,1],5),('order5 from n=4',[1,2,-2,-1,1],4)]:
    f=chk(co,st); print(name,'failures',len(f),f[:5])
# does the printed order-4 recurrence hold anywhere? and smallest valid start for order5
f=chk([1,2,-2,-1,1],5)
for st in range(5,0,-1):
    if chk([1,2,-2,-1,1],st) : print('order5 first fail start',st); break
# g.f. series
num=[1,3,2,-1]; den=[1,-1,-2,2,1,-1]  # (1-x)^3(1+x)^2
den2=[1]
def mul(p,q):
    r=[0]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q): r[i+j]+=x*y
    return r
d=[1]
for f_ in [[1,-1]]*3+[[1,1]]*2: d=mul(d,f_)
print('denominator',d)
ser=[]
for n in range(60):
    v=(num[n] if n<len(num) else 0)-sum(d[i]*ser[n-i] for i in range(1,min(n,len(d)-1)+1))
    ser.append(v)
print('gf series ok',ser==a[:60])
# A: the "n>4" order-5 recurrence needs n>=5; numerator degree 3 so valid n>=4? 
print('numerator deg 3 < 5 so order5 holds from n>=5; at n=4 holds?',a[4]==sum(c*a[3-i] for i,c in enumerate([1,2,-2,-1,1][:4]))+1*a[-1] if False else '')

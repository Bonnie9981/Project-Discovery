# Critic 獨立重算 A283644（Rule 694，二維 5 鄰居 outer totalistic）。不 import 專案程式。
# 規則由條目 Mathematica 程式還原：核 {{0,2,0},{2,1,2},{0,2,0}}，v = center + 2*(4 鄰居和)，
# new = rule[[10-v]]，rule=IntegerDigits[694,2,10]（高位在前）=> new = (694 >> v) & 1。
import sys
raw=open('/home/user/project-discovery/data/oeis/oeisdata/seq/A283/A283644.seq').read()
data=[]
for l in raw.splitlines():
    if l.startswith(('%S','%T','%U')): data+=[int(x) for x in l.split(' ',2)[2].split(',') if x]
print('DATA len',len(data))
digits=[int(b) for b in format(694,'010b')]  # IntegerDigits[694,2,10]
print('rule digits (MSB first)',digits)
# Mathematica rule[[10-v]] 是 1-indexed => digits[10-v-1]
tbl=[digits[10-v-1] for v in range(10)]
print('table by v=c+2s',tbl,' equals bit v of 694:',tbl==[(694>>v)&1 for v in range(10)])
N=500
G=2*N+5; c0=G//2
import array
grid=[[0]*G for _ in range(G)]
grid[c0][c0]=1
res=[]
def xaxis(g,n):
    # 第 n 階段，x 軸（中心列）從最左邊緣 (c0-n) 到原點 (c0)，由左到右 n+1 個格
    return ''.join(str(g[c0][x]) for x in range(c0-n,c0+1))
res.append(xaxis(grid,0))
for n in range(1,N+1):
    new=[[0]*G for _ in range(G)]
    lo=c0-n; hi=c0+n
    for y in range(lo,hi+1):
        gy=grid[y]; gu=grid[y-1]; gd=grid[y+1]; ny=new[y]
        for x in range(lo,hi+1):
            v=gy[x]+2*(gy[x-1]+gy[x+1]+gu[x]+gd[x])
            ny[x]=(694>>v)&1
    grid=new
    res.append(xaxis(grid,n))
    # 檢查沒有長出邊緣
sim=[int(s) for s in res]  # 當十進位數字讀（前導 0 被丟掉）
print('sim matches DATA (first %d):'%len(data), sim[:len(data)]==data)
# 注意：Mathematica 版：FromDigits[Part[ca[[i]][[i]],Range[1,i]],10]，其中 i=n+1 → 取 n+1 個格 ✓
print('a(0..4)=',res[:5])
# Barker
def fails(co_pairs,start,N=N):
    return [n for n in range(start,N+1) if sim[n]!=sum(c*sim[n-k] for k,c in co_pairs)]
fb=fails([(1,10),(8,1),(9,-10)],11); print('Barker rec n>11 fails count',len(fb),'first',fb[:5],'; holds for n in 12..? ->',[n for n in range(12,N+1) if n not in fb][:10])
# g.f. Barker：分子/分母直接展開
num=[1,1,1,-99,1,-99,-9999,1009901,0,-100,-10000,1010000,-100000000]
def mul(p,q):
    r=[0]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q): r[i+j]+=x*y
    return r
d=[1]
for f in ([1,-1],[1,1],[1,-10],[1,0,1],[1,0,0,0,1]): d=mul(d,f)
ser=[]
for n in range(N+1):
    v=(num[n] if n<len(num) else 0)-sum(d[i]*ser[n-i] for i in range(1,min(n,len(d)-1)+1))
    ser.append(v)
gf=[n for n in range(N+1) if ser[n]!=sim[n]]
print('Barker g.f. mismatch indices (first 12):',gf[:12],' count',len(gf),' matches n<=',gf[0]-1)
# 新猜想
fn=fails([(2,1),(8,10**8),(10,-10**8)],16)
print('new conj a(n)=a(n-2)+1e8 a(n-8)-1e8 a(n-10), n>15, failures n=16..%d:'%N,len(fn))
for st in range(10,16):
    f=fails([(2,1),(8,10**8),(10,-10**8)],st)
    print(' start',st,'fails',len(f),f[:4])
# 最小有效起點
first=min(n for n in range(10,N+1) if all(sim[m]==sim[m-2]+10**8*sim[m-8]-10**8*sim[m-10] for m in range(n,N+1)))
print('smallest n0 such that conj holds for all n0..%d :'%N,first)
# 位元模式：寬度（位數）隨 n
print('lengths of a(n) as decimal digit strings (n=0..20):',[len(str(x)) for x in sim[:21]])
print('n with leading zero in x-axis string:',[n for n in range(N+1) if res[n][0]=='0'][:10])
print('--- g.f. 展開前 16 項 vs 資料（debug）')
for n in range(16): print(n,ser[n],sim[n],'OK' if ser[n]==sim[n] else 'DIFF')
print('den',d)

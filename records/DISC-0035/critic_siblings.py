# Critic：驗證說明文件的旁支主張（獨立程式，不 import 專案）。
# (A) A269635/36/38/39 條目遞迴對自己的 DP（K=4,5,7,8 個值）到 300 項成立嗎、從哪個 n 起？
# (B) A283645/46/47 的 Barker 遞迴「n>11」在哪裡開始成立？
# (C) A283644「右端尾巴固定、左邊長新圖案、每 8 步重複」是否屬實？
import re
def seqdata(path):
    raw=open(path).read(); d=[]
    for l in raw.splitlines():
        if l.startswith(('%S','%T','%U')): d+=[int(x) for x in l.split(' ',2)[2].split(',') if x]
    return d
def Ftext(path):
    return [l for l in open(path).read().splitlines() if l.startswith('%F')]
base='/home/user/project-discovery/data/oeis/oeisdata/seq/'
def dp(K,N):
    st={(c,None):1 for c in range(K)}; out=[K]
    for n in range(2,N+1):
        ns={}
        for (c,r),v in st.items():
            for d in range(K):
                if d==c:
                    if r is not None and d-r not in (2,-1): continue
                    key=(d,d)
                else: key=(d,r)
                ns[key]=ns.get(key,0)+v
        st=ns; out.append(sum(st.values()))
    return out
for aid,K in [('A269635',4),('A269636',5),('A269638',7),('A269639',8)]:
    a=dp(K,300); D=seqdata(base+aid[:4]+'/'+aid+'.seq')
    t=[l for l in Ftext(base+aid[:4]+'/'+aid+'.seq') if 'Empirical: a(n)' in l][0]
    terms=re.findall(r'([+-]?\s*\d+)\*a\(n-(\d+)\)',t)
    co={int(k):int(c.replace(' ','')) for c,k in terms}
    k=max(co)
    bad=[n for n in range(k+1,301) if a[n-1]!=sum(c*a[n-1-j] for j,c in co.items())]
    # 最早從哪個 n 起，所有 n'>=n 都成立
    first=(max(bad)+1) if bad else k+1
    print(aid,'K=',K,'DP=DATA:',a[:len(D)]==D,'order',k,'failures n=%d..300:'%(k+1),len(bad),bad[:4],'valid from n=',first)
# (B),(C): Rule 694 sim
N=200
G=2*N+5;c0=G//2
g=[[0]*G for _ in range(G)];g[c0][c0]=1
L=[];
def snap(g,n): return [g[c0][x] for x in range(c0-n,c0+n+1)]
rows=[snap(g,0)]
for n in range(1,N+1):
    new=[[0]*G for _ in range(G)]
    for y in range(c0-n,c0+n+1):
        for x in range(c0-n,c0+n+1):
            v=g[y][x]+2*(g[y][x-1]+g[y][x+1]+g[y-1][x]+g[y+1][x]); new[y][x]=(694>>v)&1
    g=new; rows.append(snap(g,n))
def left(n): return rows[n][:n+1]   # x=-n..0
def right(n): return rows[n][n:]    # x=0..n
s10=lambda b:int(''.join(map(str,b)))
s2=lambda b:int(''.join(map(str,b)),2)
fam={'A283644':[s10(left(n)) for n in range(N+1)],
     'A283645':[s10(right(n)) for n in range(N+1)],   # origin to right edge，二進位寫法讀成十進位數字
     'A283646':[s2(left(n)) for n in range(N+1)],
     'A283647':[s2(right(n)) for n in range(N+1)]}
for aid in ['A283644','A283645','A283646','A283647']:
    D=seqdata(base+aid[:4]+'/'+aid+'.seq'); a=fam[aid]
    print(aid,'sim=DATA(%d terms):'%len(D),a[:len(D)]==D)
    t=[l for l in Ftext(base+aid[:4]+'/'+aid+'.seq') if 'a(n) =' in l or 'a(n)=' in l][0]
    print('  printed:',t[11:90])
    # 公式形式 a(n)=p*a(n-2)+a(n-8)-p*a(n-10) 或 10a(n-1)...
    if aid=='A283644': co={1:10,8:1,9:-10}
    else:
        co={int(k):int(c) for c,k in re.findall(r'([+-]?\d*)\*?a\(n-(\d+)\)',t[11:]) if False} 
        m=re.search(r'a\(n\) = (\d+)\*a\(n-2\) \+ a\(n-8\) - (\d+)\*a\(n-10\)',t)
        m2=re.search(r'a\(n\) = a\(n-2\) \+ (\d+)\*a\(n-8\) - (\d+)\*a\(n-10\)',t)
        if m: co={2:int(m.group(1)),8:1,10:-int(m.group(2))}
        elif m2: co={2:1,8:int(m2.group(1)),10:-int(m2.group(2))}
        else: print('  parse fail',t); continue
    bad=[n for n in range(10,N+1) if a[n]!=sum(c*a[n-j] for j,c in co.items())]
    print('  printed recurrence failures (n=10..%d) count'%N,len(bad),'last failing n =',max(bad) if bad else None,' => valid from n =',(max(bad)+1) if bad else None)
    if aid=='A283644':
        co2={2:1,8:10**8,10:-10**8}
    else: co2=None
# 試 A283645..47 的 a(n-2)+c a(n-8)-c a(n-10) 形（當 Barker 的 n>11 對的話只差起點）
# (C) 尾巴固定？
a=fam['A283644']
print('(C) 尾巴：a(n) 的最後 8 位十進位是否隨 n 固定？')
for n in range(6,26): print(n,str(a[n])[-12:])
print('尾 8 位在 n=8..200 的不同取值:',sorted(set(str(a[n])[-8:] for n in range(8,201)))[:10])
print('(C2) 前 12 位（左端）在 n=8..30:')
for n in range(8,24): print(n,str(a[n])[:14])

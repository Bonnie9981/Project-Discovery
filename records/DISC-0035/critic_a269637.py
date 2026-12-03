# Critic 獨立重算 A269637。不 import 專案程式。
# (1) 暴力列舉 n<=9（6^9=10M，用 itertools，逐字串檢查）
# (2) 我自己的 DP：狀態 (最後字母, 最後一個重複值或 None)，共 6*7=42 狀態，數到 n=300，
#     並用 Fraction 精確解 Cayley-Hamilton 以外的獨立檢查：直接用 DATA 解線性遞迴 / 驗證 order-13 在 n=14..300。
import itertools, sys
from fractions import Fraction
raw=open('/home/user/project-discovery/data/oeis/oeisdata/seq/A269/A269637.seq').read()
data=[]
for l in raw.splitlines():
    if l.startswith(('%S','%T','%U')): data+=[int(x) for x in l.split(' ',2)[2].split(',') if x]
print('DATA len',len(data))
K=6
def ok_adj(t):
    prev=None
    for i in range(1,len(t)):
        if t[i]==t[i-1]:
            v=t[i]
            if prev is not None and v-prev not in (2,-1): return False
            prev=v
    return True
def ok_any(t):
    # 另一種解讀：「重複值」=該值在字串中出現第二次以上的位置（出現過的值再出現）
    seen=set(); prev=None
    for x in t:
        if x in seen:
            if prev is not None and x-prev not in (2,-1): return False
            prev=x
        seen.add(x)
    return True
for n in range(1,8):
    ca=sum(ok_adj(t) for t in itertools.product(range(K),repeat=n))
    cb=sum(ok_any(t) for t in itertools.product(range(K),repeat=n))
    print(n,'DATA',data[n-1],'adjacent-equal reading',ca,'seen-before reading',cb)
# n=8,9 only adjacent reading
for n in (8,9):
    ca=sum(ok_adj(t) for t in itertools.product(range(K),repeat=n))
    print(n,'DATA',data[n-1],'adjacent reading',ca)
sys.stdout.flush()
# DP
def dp(N):
    st={}
    for c in range(K): st[(c,None)]=1
    out=[sum(st.values())]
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
    return out,len(st)
a,nst=dp(400)
print('DP matches DATA(1..20):',a[:len(data)]==data,' reachable states at n=400:',nst)
# recurrences
printed=[29,-330,1730,-2815,-9981,36088,31192,-161403,-158561,291970]
ext=printed+[None]*3
def fails(co,start,N=400):
    k=len(co); return [n for n in range(start,N+1) if a[n-1]!=sum(c*a[n-1-i-1] for i,c in enumerate(co))]
f=fails(printed,11); print('printed order10: failures n=11..400:',len(f),f[:5], '(n=11 fails?)', 11 in f)
# 求最小階遞迴：以 Fractions 高斯消去，在 a 的 400 項上
def solve(k,start=None):
    # 用 n=start.. 的 k 個方程解 c_i，再驗證其餘
    start=start or k+1
    rows=[[Fraction(a[n-1-i-1]) for i in range(k)]+[Fraction(a[n-1])] for n in range(start,start+k)]
    for c in range(k):
        p=next((r for r in range(c,k) if rows[r][c]!=0),None)
        if p is None: return None
        rows[c],rows[p]=rows[p],rows[c]
        rows[c]=[x/rows[c][c] for x in rows[c]]
        for r in range(k):
            if r!=c and rows[r][c]!=0:
                f_=rows[r][c]; rows[r]=[x-f_*y for x,y in zip(rows[r],rows[c])]
    return [rows[i][k] for i in range(k)]
for k in (10,11,12,13):
    co=solve(k,40)
    if co is None: print('order',k,'singular'); continue
    allint=all(x.denominator==1 for x in co)
    co2=[int(x) for x in co] if allint else None
    bad=[n for n in range(k+1,401) if sum(c*a[n-2-i] for i,c in enumerate(co))!=a[n-1]]
    print('order',k,'fit at n=40..: integer',allint,'failures in n=%d..400:'%(k+1),len(bad),'first',bad[:3])
    if k==13: fit13=co2
print('fit13',fit13)
claim=printed+[583350,364874,80630]
# 注意 DISC 說「再加 +583350·a(n−11) +364874·a(n−12) +80630·a(n−13)」
print('claim13 == fit13:',claim==fit13)
bad=[n for n in range(14,401) if a[n-1]!=sum(c*a[n-2-i] for i,c in enumerate(claim))]
print('claim13 failures n=14..400:',len(bad))
bad=[n for n in range(11,14) if a[n-1]!=sum(c*a[n-2-i] for i,c in enumerate(claim))]
print('claim13 failures n=11..13 (預期 n>13 才保證):',bad)
# 最小遞迴階（Berlekamp-Massey 簡版：找最小 k 使得 k 階遞迴在 n>k.. 成立，從 n=k+1 起）
for k in range(1,20):
    co=solve(k,k+1+30)
    if co is None: continue
    bad=[n for n in range(k+1,401) if sum(c*a[n-2-i] for i,c in enumerate(co))!=a[n-1]]
    if not bad: print('minimal homogeneous order (all n>k) =',k); break
else: print('no order<20 valid for all n>k')
# 從某點之後成立的最小階
for k in range(1,20):
    co=solve(k,100)
    if co is None: continue
    bad=[n for n in range(101,401) if sum(c*a[n-2-i] for i,c in enumerate(co))!=a[n-1]]
    if not bad:
        first=min(n for n in range(k+1,401) if all(sum(c*a[m-2-i] for i,c in enumerate(co))==a[m-1] for m in range(n,401)))
        print('minimal order eventually =',k,'valid from n=',first); break

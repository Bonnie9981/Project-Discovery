# Critic：抽查 ca_ranges.json 三條（A265283 Rule 94 ON 數、A266595 Rule 37 OFF 數、A266612 Rule 41 中柱二進位）。獨立程式。
import json
def sim(rule,N):
    rows=[[1]]
    row=[1]
    for n in range(N):
        p=[0,0]+row+[0,0]
        # Rule 37/41/94 的 000 -> 取決於 rule bit0；37、41 為奇數（000->1）！背景會閃爍
        row=[(rule>>(4*p[i]+2*p[i+1]+p[i+2]))&1 for i in range(len(p)-2)]
        rows.append(row)
    return rows
def bg_ok(rule): return rule&1==0
def sim_bg(rule,N):
    # Mathematica CellularAutomaton[rule,{{1},0},..] 背景 0 的奇數規則：背景交替 0/1；取每步中心 2n+1 格
    W=2*N+6; row=[0]*W; row[W//2]=1; rows=[]
    c=W//2
    rows.append(row[c:c+1])
    for n in range(1,N+1):
        new=[0]*W
        for i in range(W):
            l=row[i-1] if i>0 else row[0]; r=row[i+1] if i<W-1 else row[-1]
            new[i]=(rule>>(4*l+2*row[i]+r))&1
        row=new
        rows.append(row[c-n:c+n+1])
    return rows
N=500
def true_start(A,q,off=0):
    d=len(q)-1
    bad=[n for n in range(off+d,len(A)) if sum(q[i]*A[n-i] for i in range(d+1))!=0]
    return (max(bad)+1 if bad else off+d), bad
# A265283
R=sim_bg(94,N); on=[sum(r) for r in R]
print('A265283 DATA-match first 25:',on[:25]==[1,3,4,6,6,8,8,10,10,12,12,14,14,16,16,18,18,20,20,22,22,24,24,26,26])
print(' ',true_start(on,[1,-1,-1,1]))
# A266595 : OFF cells, Rule 37
R=sim_bg(37,N); off=[len(r)-sum(r) for r in R]
print('A266595 off[:12]',off[:12],'DATA 0,2,2,5,6,5,10,5,14,5,18,5')
print(' ',true_start(off,[1,0,-2,0,1]))
# A266612: Rule 41 middle column binary read as decimal digits ('Take middle ..., FromDigits')
R=sim_bg(41,N); mid=[r[len(r)//2] for r in R]
mb=[int(''.join(map(str,mid[:n+1]))) for n in range(N+1)]
print('A266612 mid_b[:8]',mb[:8])
print(' ',true_start(mb,[1,-10,-1,10]))
d=json.load(open('ca_ranges.json'))
for r in d:
    if r[0] in('A265283','A266595','A266612'):print('project',r[:8])

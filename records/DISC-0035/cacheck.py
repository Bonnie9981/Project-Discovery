import json,re,sys
sys.path.insert(0,'.')
import numpy as np
from discovery.arrays.ca2d import evolve, evolve1d
from discovery.arrays.avoid3 import seq_data, parse_claim
from discovery.oeisdb import entry_text
S=int(sys.argv[1]) if len(sys.argv)>1 else 300
def bits2(b): return int(''.join(map(str,b)) or '0',2)
def bits10(b): return int(''.join(map(str,b)) or '0')
def cands2d(code,moore):
    E=evolve(code,S,moore); C={}
    on=[int(e.sum()) for e in E]
    C['on']=on; C['diff']=[on[i+1]-on[i] for i in range(len(on)-1)]
    ps=[];t=0
    for v in on: t+=v; ps.append(t)
    C['psum']=ps
    C['pow2']=[on[2**k-1] for k in range(0,9) if 2**k-1<len(on)]
    L=[list(e[n][:n+1]) for n,e in enumerate(E)]; R=[list(e[n][n:]) for n,e in enumerate(E)]
    D={'tl':[list(np.diag(e)[:n+1]) for n,e in enumerate(E)],
       'br_o':[list(np.diag(e)[n:]) for n,e in enumerate(E)],
       'tr':[list(np.diag(e[:, ::-1])[:n+1]) for n,e in enumerate(E)],
       'bl_o':[list(np.diag(e[:, ::-1])[n:]) for n,e in enumerate(E)]}
    for nm,V in [('xl',L),('xr',R)]+list(D.items()):
        C[nm+'_b']=[bits10(v) for v in V]; C[nm+'_d']=[bits2(v) for v in V]
        C[nm+'_brev']=[bits10(v[::-1]) for v in V]; C[nm+'_drev']=[bits2(v[::-1]) for v in V]
    return C
def cands1d(code):
    E=evolve1d(code,S); C={}
    on=[int(e.sum()) for e in E]; C['on']=on; C['off']=[len(e)-o for e,o in zip(E,on)]
    t=0;ps=[]
    for v in on: t+=v; ps.append(t)
    C['tot']=ps
    mid=[int(e[n]) for n,e in enumerate(E)]
    C['mid_b']=[bits10(mid[:n+1]) for n in range(len(mid))]; C['mid_d']=[bits2(mid[:n+1]) for n in range(len(mid))]
    C['row_b']=[bits10(list(e)) for e in E]; C['row_d']=[bits2(list(e)) for e in E]
    return C
def resid_bad(A,q,lo,hi):
    d=len(q)-1
    return [n for n in range(max(lo,min(A)+d),hi+1) if n in A and all((n-i) in A for i in range(d+1)) and sum(q[i]*A[n-i] for i in range(d+1))!=0]
S_=json.load(open('records/DISC-0035/summary_248.json'))
out=[]
for o in S_:
    if not o['ca']: continue
    a=o['a']; t=entry_text(a); nm=o['name']
    m=re.search(r'Rule (\d+)',nm)
    if not m: print(a,'norule'); continue
    code=int(m.group(1))
    if 'elementary' in nm: C=cands1d(code)
    else: C=cands2d(code,'9-celled' in nm or 'Moore' in nm)
    off=int(re.search(r'^%O \S+ (-?\d+)',t,re.M).group(1)); D=seq_data(a)
    hit=[k for k,v in C.items() if v[:len(D)]==D]
    if not hit:
        hit=[k+'+1' for k,v in C.items() if v[1:len(D)+1]==D]
    if not hit: out.append((a,'NOMATCH',nm[:60])); print(a,'NOMATCH',nm[:70]); continue
    k=hit[0]; sh=1 if k.endswith('+1') else 0; V=C[k.replace('+1','')]
    A={off+i:V[i+sh] for i in range(len(V)-sh)}
    pre=o['row'][-1][:60]
    full=next((l[11:] for l in t.splitlines() if l.startswith('%F') and l[11:].startswith(pre[:50])),None)
    cl=parse_claim(full) if full else None
    if cl is None or cl.kind=='gf' or not getattr(cl,'q',None):
        print(a,k,'claim?',(full or pre)[:60]); out.append((a,k,'noclaim',full)); continue
    q=cl.q; N=max(A)
    bad=resid_bad(A,q,off,N)
    stated=o['row'][0] if o['cat']=='R' else o['row'][0]
    true_start=(max(bad)+1) if bad else off+len(q)-1
    lastbad_in_data=[b for b in bad if b<=off+len(D)-1]
    out.append((a,k,o['cat'],stated,true_start,N,len(D),bad[:6],full))
    print(a,k,o['cat'],'stated',stated,'true_start',true_start,'checked_to',N,'DATA',len(D),'bad',bad[:8])
json.dump(out,open('records/DISC-0035/ca_ranges.json','w'))

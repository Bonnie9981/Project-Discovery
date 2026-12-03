from itertools import product
from collections import defaultdict
rows=list(product((0,1),repeat=3))
def med(a,b,c): return sorted((a,b,c))[1]
N=int(__import__("sys").argv[1])
# state: (row_{i}, row_{i+1}, last v) after placing rows up to i+1
st=defaultdict(int)
for r0 in rows:
    for r1 in rows: st[(r0,r1,None)]+=1
res=[]
for n in range(1,N+1):
    ns=defaultdict(int)
    for (r0,r1,v),c in st.items():
        for r2 in rows:
            w=r0[0]+r1[1]+r2[2]-med(r0[2],r1[1],r2[0])
            if v is None or w>=v: ns[(r1,r2,w)]+=c
    st=ns; res.append(sum(st.values()))
print(res[:22])

# check Hardin's order-18 recurrence; states: (row i, row i+1, last v), v in -1..3 -> at most 64*5 + 64 = 384
sys_path = __import__("sys").path; sys_path.insert(0, "records/DISC-0035")
from bm import first_valid
h = [8,-13,-48,189,-186,-159,930,-2020,1910,440,-3300,5625,-6150,3525,-750,-625,1250,-625]
fv, bad = first_valid(res, h)
print("states at end:", len(st), "; Hardin recurrence fails at n =", [b + 1 for b in bad], "; holds n =", fv + 1, "..", len(res))

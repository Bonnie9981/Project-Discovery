import json,re,sys
sys.path.insert(0,'.')
from discovery.oeisdb import entry_text
d=json.load(open('records/DISC-0034/datascan_triage.json'))
rows=[('R',)+tuple(r) for r in d['range']]+[('F',)+tuple(r) for r in d['fail_late']]
out=[]
for r in rows:
    a=r[1]; t=entry_text(a)
    L=t.splitlines()
    name=next(l[11:] for l in L if l.startswith('%N'))
    ca='cellular automat' in name.lower() or 'Rule ' in name
    E=[l[11:] for l in L if l.startswith('%E')]
    out.append(dict(cat=r[0],a=a,row=r[2:],name=name,ca=ca,E=E))
json.dump(out,open('records/DISC-0035/summary_248.json','w'),ensure_ascii=False)
import collections
print(collections.Counter((o['cat'],o['ca']) for o in out))
for o in out:
    if not o['ca']: print(o['cat'],o['a'],o['name'][:90])

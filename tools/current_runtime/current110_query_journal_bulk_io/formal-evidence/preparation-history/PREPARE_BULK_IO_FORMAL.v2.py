#!/usr/bin/env python3
"""Derive the isolated v10 full65/machine64/dual3043 route from complete v9 sources."""
import ast,hashlib,json,re,shutil
from pathlib import Path
ROOT=Path('/workspace/heptatorch-query-journal-bulk-formal-v2')
PUBLISHED=Path('/workspace/heptatorch-query-journal-bulk-formal-v1/inputs')
PRIOR=Path('/workspace/heptatorch-numeric-query-journal-recovery-v2')
WORK=Path('/tmp/heptatorch-query-journal-bulk-formal-v2')
CANONICAL=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110')
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'complete create-only file')
class Edit:
    def __init__(self,b):self.before=b;self.value=b;self.steps=[]
    def change(self,b,a,count=1):
        if isinstance(b,str):b=b.encode()
        if isinstance(a,str):a=a.encode()
        need(self.value.count(b)==count,'exact edit count: '+repr(b[:120]))
        cursor=0
        for _ in range(count):
            old=self.value;o=old.index(b,cursor);new=old[:o]+a+old[o+len(b):];cursor=o+len(a)
            self.steps.append({'before':pin(old),'after':pin(new),'offset':o,'before_utf8':b.decode(),'after_utf8':a.decode()});self.value=new
    def all(self,b,a):
        count=self.value.count(b.encode());need(count>0,'present exact namespace');self.change(b,a,count)
    def relation(self):
        value=self.value
        for s in reversed(self.steps):
            o=s['offset'];a=s['after_utf8'].encode();b=s['before_utf8'].encode();need(pin(value)==s['after']and value[o:o+len(a)]==a,'full reverse input');value=value[:o]+b+value[o+len(a):];need(pin(value)==s['before'],'full reverse output')
        need(value==self.before,'complete source restoration')
        return {'before':dict(pin(self.before),whole_utf8=self.before.decode()),'after':dict(pin(self.value),whole_utf8=self.value.decode()),'steps':self.steps}
def derive(name,source,changes):
    e=Edit(source)
    for before,after,count in changes:e.change(before,after,count)
    ast.parse(e.value);compile(e.value,name,'exec');put(ROOT/name,e.value);return e
def main():
    need(not (ROOT/'original').exists()and not WORK.exists(),'fresh formal preparation inputs and working root')
    WORK.mkdir()
    for p in sorted(PUBLISHED.rglob('*')):
        if p.is_file():put(ROOT/'inputs'/p.relative_to(PUBLISHED),p.read_bytes())
    original_rows=json.loads((PRIOR/'original/INPUTS.json').read_bytes())
    for row in original_rows:
        b=(PRIOR/'original'/(row['name']+'.txt')).read_bytes();need(pin(b)=={k:row[k]for k in ('bytes','sha256')},'full original fixed input '+row['name']);put(ROOT/'original'/(row['name']+'.txt'),b)
    put(ROOT/'original/INPUTS.json',(PRIOR/'original/INPUTS.json').read_bytes())
    ledger=json.loads((ROOT/'inputs/DELIVERY_LEDGER.original.json').read_bytes());inputs=[]
    for row in ledger['files']:
        p=ROOT/'inputs'/row['name']
        if p.exists():
            b=p.read_bytes();need(pin(b)=={k:row[k]for k in ('bytes','sha256')},'complete root v10 input '+row['name']);inputs.append(row)
    old=(PRIOR/'original/owners.txt').read_bytes();v9=(PRIOR/'checkpoint/05-owners.hepta').read_bytes();new=(ROOT/'inputs/owners.after.hepta').read_bytes()
    need(pin(old)=={'bytes':20509,'sha256':'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'},'exact canonical Owner')
    r=json.loads((ROOT/'inputs/OWNER_IO_COMPLETE_INVERSE.json').read_bytes());s=r['step'];o=s['offset'];a=s['before_utf8'].encode();b=s['after_utf8'].encode()
    need(pin(v9)==r['before']and pin(new)==r['after']and v9[o:o+len(a)]==a and v9[:o]+b+v9[o+len(a):]==new,'complete published v9 to v10 source edit')
    need(new[o:o+len(b)]==b and new[:o]+a+new[o+len(b):]==v9,'complete published source inverse')
    owner=Edit(old);owner.change(old,v9);owner.change(a,b)
    need(owner.value==new,'whole canonical-v9-v10 composition')
    relation=owner.relation();relation.update(schema='heptatorch.owner-query-journal.canonical-v10-complete-source-relation.v1',published_bulk_inverse=pin((ROOT/'inputs/OWNER_IO_COMPLETE_INVERSE.json').read_bytes()),canonical_modified=False,native_qualification=None)
    put(ROOT/'checkpoint/05-owners.hepta',new);put(ROOT/'checkpoint/06-COMPLETE_SOURCE_RELATION.json',enc(relation))
    source=(PRIOR/'formal-push-delta-v1/PREPARE_FORMAL_QUERY_JOURNAL.v6.py').read_bytes();e=Edit(source)
    e.change("ROOT=Path('/workspace/heptatorch-numeric-query-journal-recovery-v2')","ROOT=Path("+repr(str(ROOT))+")")
    e.change("WORK=Path('/tmp/heptatorch-numeric-query-journal-recovery-v2')","WORK=Path("+repr(str(WORK))+")")
    e.change("baseline=WORK/'baseline'","baseline=Path("+repr(str(CANONICAL))+")")
    e.change("OWNER={'bytes':52179,'sha256':'91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}","OWNER="+repr(pin(new)))
    e.all('current110_query_journal','current110_query_journal_bulk_io')
    e.all('current110-query-journal','current110-query-journal-bulk-io')
    e.all('heptatorch-query-journal-','heptatorch-query-journal-bulk-io-')
    e.all('query-journal-complete-original3043-','query-journal-bulk-io-complete-original3043-')
    e.all('isolated-owner-query-journal-v9-source110','isolated-owner-query-journal-v10-bulk-io-source110')
    e.all('canonical-to-v9','canonical-to-v10-bulk-io')
    e.all('OWNERS_V9_COMPLETE_RELATION.json','OWNERS_V10_COMPLETE_RELATION.json')
    e.all('26594','26586')
    e.change("sum(n in imports for n in calls)==66,'exact owners external66'","sum(n in imports for n in calls)==58,'exact owners external58'")
    e.change('owners_external_calls_after=66','owners_external_calls_after=58')
    e.change('Isolated Owner query journal full65 machine64 original3043','Isolated Owner journal bulk IO full65 machine64 original3043')
    e.change("'exact v9 owner'","'exact v10 bulk IO owner'")
    ast.parse(e.value);compile(e.value,'PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py','exec');put(ROOT/'PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py',e.value)
    f=Edit((PRIOR/'FINALIZE_FORMAL_QUERY_JOURNAL.v1.py').read_bytes());f.all('current110_query_journal','current110_query_journal_bulk_io');ast.parse(f.value);put(ROOT/'FINALIZE_FORMAL_QUERY_JOURNAL_BULK_IO.py',f.value)
    t=Edit((PRIOR/'CHECK_FORMAL.template.v2.py').read_bytes());t.all('current110_query_journal','current110_query_journal_bulk_io');t.all('current110-query-journal','current110-query-journal-bulk-io')
    t.change("{'bytes':52179,'sha256':'91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}",repr(pin(new)))
    t.change('canonical20509 -> v9 direct edit','canonical20509 -> v10 direct edit')
    ast.parse(t.value);put(ROOT/'CHECK_FORMAL_BULK_IO.template.py',t.value)
    inverses={'schema':'heptatorch.owner-query-journal.bulk-io-formal-generators.v1','factory':e.relation(),'finalizer':f.relation(),'checker':t.relation(),'canonical_owner':relation,'only_source_preparation':True,'native_or_full3043_qualification':None}
    put(ROOT/'COMPLETE_PREPARATION_INVERSES.json',enc(inverses))
    summary={'schema':'heptatorch.owner-query-journal.bulk-io-formal-preparation-inputs.v1','status':'PREPARED_ONLY','published_inputs':inputs,'all_original_inputs':original_rows,'canonical_owner':pin(old),'v9_owner':pin(v9),'v10_owner':pin(new),'new_owner_external_calls':58,'new_all64_external_calls_expected':26586,'native_qualification':None}
    put(ROOT/'PREPARATION_INPUTS.json',enc(summary));print(json.dumps({'status':'PREPARED_ONLY','owner':pin(new),'generator':pin(e.value),'whole_inverse':pin(enc(inverses))},sort_keys=True))
if __name__=='__main__':main()

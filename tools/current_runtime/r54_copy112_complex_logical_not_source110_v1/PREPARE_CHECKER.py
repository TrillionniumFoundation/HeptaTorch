"""Derive focused local integrity controls with an unchanged budget child."""
from pathlib import Path
import ast,hashlib,json

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'logical-not-source110-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b)

def main():
 original=(OLD/'CHECK_LOGICAL_NOT_MATERIALIZER.py').read_bytes();current=original;steps=[]
 def edit(a,b):
  nonlocal current
  a,b=a.encode(),b.encode();assert a!=b and current.count(a)==1
  off=current.index(a);new=current[:off]+b+current[off+len(a):]
  steps.append(dict(offset=off,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(current),whole_after=pin(new)));current=new
 edit("BASE=W.parent.parent/'precision-logical-not-v1/inputs/current110'","BASE=Path('/tmp/heptatorch-copy112-logical-not-combined-v1/candidate')")
 before=""" D=runpy.run_path(str(W/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py'))
 q=D['FROZEN'];m={}
 for key,name in [('source_index','SOURCE_INDEX.prepared.json'),('origin_index','ORIGIN_SOURCE_INDEX.prepared.json'),('member_map','MEMBER_PATH_MAP.prepared.json'),('parent_source_relation','COMPLETE110_DERIVATION.json')]:m[q[key]['path']]=W/'original/unified-parent'/name
 m[q['parent_materialization']['path']]=W/'original/UNIFIED_SOURCE_REPORT.actual.json'
"""
 after=""" D=runpy.run_path(str(W/'prepared/MATERIALIZE_COMPLEX_COPY_SOURCE110.py'))
 q=D['FROZEN'];m={}
 for key,name in [('source_index','SOURCE_INDEX.actual.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_map','MEMBER_PATH_MAP.json'),('parent_source_relation','COMPLETE110_SOURCE_RELATION.json'),('parent_materialization','SOURCE_REPORT.actual.json')]:m[q[key]['path']]=W/'original'/name
"""
 edit(before,after)
 edit(" inv=json.loads((W/'prepared/MATERIALIZER_WHOLE_INVERSE.json').read_bytes());current=(W/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py').read_bytes()", """ # Rebind all envelope pins to exercise the seven-body predicate itself.
 pp=copy.deepcopy(p);patch=json.loads(pp['patch_utf8']);prepared=json.loads(pp['prepared_relation_utf8'])
 name='retained_enable';body=patch['preserved_copy_functions'][name]['whole_utf8']+' '
 witness=dict(pin=pin(body.encode()),whole_utf8=body)
 patch['preserved_copy_functions'][name]=witness;prepared['preserved_copy_functions'][name]=witness
 pp['patch_utf8']=enc(patch).decode();pp['prepared_relation_utf8']=enc(prepared).decode()
 pp['request']['patch']=pin(pp['patch_utf8'].encode());pp['request']['prepared_relation']=pin(pp['prepared_relation_utf8'].encode())
 saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
 try:reject('rebound-preserved-copy-whole-body',lambda:D['derive'](read,pp))
 finally:D['derive'].__globals__['FROZEN']=saved
 for name,change in [('parent-schema',lambda x:x.__setitem__('schema','r54.logical-not.complete110-materialization-proof.v1')),('parent-seven-scope',lambda x:x.__setitem__('changed_members',5)),('parent-source-qualification',lambda x:x.__setitem__('full_SOURCE_admission',True))]:
  parent=json.loads(m[p['request']['parent_materialization']['path']].read_bytes());change(parent);raw=enc(parent);pp=copy.deepcopy(p)
  pp['request']['parent_materialization'].update(pin(raw));saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
  def bad_parent(e):return raw if e['path']==pp['request']['parent_materialization']['path']else read(e)
  try:reject('rebound-'+name,lambda:D['derive'](bad_parent,pp))
  finally:D['derive'].__globals__['FROZEN']=saved
 inv=json.loads((W/'prepared/MATERIALIZER_WHOLE_INVERSE.json').read_bytes());current=(W/'prepared/MATERIALIZE_COMPLEX_COPY_SOURCE110.py').read_bytes()""")
 edit("need(D['inverse'](inv,current)['edits']==7,'entire7-step controller inverse')","need(D['inverse'](inv,current)['edits']==5,'entire5-step controller inverse')")
 edit('for i in range(7):','for i in range(5):')
 edit('full_inverse_steps=7,','full_inverse_steps=5,')
 ast.parse(current);r=current
 for e in reversed(steps):
  assert pin(r)==e['whole_after'];a=e['before_utf8'].encode();b=e['after_utf8'].encode();o=e['offset'];assert r[o:o+len(b)]==b;r=r[:o]+a+r[o+len(b):];assert pin(r)==e['whole_before']
 assert r==original
 put(HERE/'CHECK_MATERIALIZER.py',current)
 put(HERE/'prepared/CHECKER_WHOLE_INVERSE.json',enc(dict(schema='r54.copy112-complex-logical-not.local-checker-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=steps)))
 print(json.dumps(dict(status='PASS_LOCAL_CHECKER_SOURCE_DERIVATION_ONLY',steps=len(steps),checker=pin(current))))

if __name__=='__main__':main()

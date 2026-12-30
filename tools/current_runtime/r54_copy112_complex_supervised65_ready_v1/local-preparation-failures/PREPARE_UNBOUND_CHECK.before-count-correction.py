"""Keep the original unbound/refusal controls and adapt exact source identities."""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent
PARENT=HERE.parent.parent/'precision-copy112-supervised65-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b)

def main():
 before=(PARENT/'CHECK_UNBOUND_ORIGINAL65.py').read_bytes();current=before;edits=[]
 def edit(label,a,b):
  nonlocal current
  a,b=a.encode(),b.encode();assert a!=b and current.count(a)==1,(label,current.count(a))
  o=current.index(a);new=current[:o]+b+current[o+len(a):];edits.append(dict(label=label,offset=o,removed=a.decode(),inserted=b.decode(),before=pin(current),after=pin(new)));current=new
 edit('current pure factory','PREPARE_COPY112_ORIGINAL65.py','PREPARE_COMPLEX_COPY_ORIGINAL65.py')
 # The factory path occurs again in the final result; replace this remaining literal explicitly.
 if b'PREPARE_COPY112_ORIGINAL65.py'in current:
  edit('current complete factory result pin','PREPARE_COPY112_ORIGINAL65.py','PREPARE_COMPLEX_COPY_ORIGINAL65.py')
 edit('current verifier filename','COPY112_SOURCE_BINDING.py','COMPLEX_COPY_SOURCE_BINDING.py')
 edit('current unbound denial text','genuine complete copy112 preparation must be bound before any read','genuine complete complex-copy preparation must be bound before any read')
 edit('all71 cumulative edits',"assert len(inv['edits'])==61","assert len(inv['edits'])==71")
 edit('all61 prior edits retained',"assert inv['edits'][:50]==parent['edits']","assert inv['edits'][:61]==parent['edits']")
 edit('genuine current parent report locator',"source_actual=Path(__file__).resolve().parent.parent/'precision-copy112-source110-v1/inputs/LOGICAL_NOT_REPORT.actual.json'", "source_actual=W.parent.parent/'precision-copy112-supervised65-v1/actual-source/REPORT.json'")
 # Both calls are the retained complete current-parent actual-read validator.
 a="SB['verify_actual_copy112_preparation']";b="SB['verify_actual_complex_copy_preparation']"
 assert current.count(a.encode())==2
 edit('parent report positive through unchanged validator',a+"(actual,proof,actual['output_rows'])",b+"(actual,proof,actual['output_rows'])")
 edit('parent report mutation checks through unchanged validator',a+"(b,proof,actual['output_rows'])",b+"(b,proof,actual['output_rows'])")
 start=current.decode().index(" patch=json.loads((W.parent/'precision-copy112-source110-v1/prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())")
 end=current.decode().index(" (W/'CAPACITY_SCOPE.json').write_bytes(enc(capacity))",start)
 new=''' patch=json.loads((W.parent/'logical-not-complex-copy-source110-v1/prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())
 function_changes=[]
 for name,r in sorted(patch['functions'].items()):
  a=r['before_utf8'].encode();b=r['after_utf8'].encode();assert pin(a)==r['before']and pin(b)==r['after']
  before=dict(blocks=len(re.findall(rb'^block ',a,re.M)),instructions=a.count(b' = '));after=dict(blocks=len(re.findall(rb'^block ',b,re.M)),instructions=b.count(b' = '))
  function_changes.append(dict(name=name,owner='scan3920v1_08',before=r['before'],after=r['after'],before_counts=before,after_counts=after,delta={k:after[k]-before[k]for k in before}))
 assert sum(x['delta']['instructions']for x in function_changes)==29 and sum(x['delta']['blocks']for x in function_changes)==2
 capacity=dict(schema='r54.complex-copy.source-capacity-scope.v1',source_functions=4470,source_blocks=44425,source_instructions=211740,whole_function_changes=function_changes,whole_file_changes=[dict(path=n,before=r['before'],after=r['after'])for n,r in sorted(patch['files'].items())],parent_copy112_native_size=None,original_image_limit=16777216,last_f7ec_native_bytes=16773120,last_f7ec_headroom_bytes=4096,new_machine_code_size=None,new_native_image_size=None,actual_new65_required=True,code_size_inferred_from_IR=False,original14_limits=q['limits'])
'''
 edit('exact three body capacity scope without image inference',current.decode()[start:end],new)
 edit('current local report schema','r54.copy112-autograd.original65-unbound-local-check.v1','r54.complex-copy.original65-unbound-local-check.v1')
 edit('retained prior cumulative declaration','all_original50_edits_retained=True,cumulative61_edits_replayed=True','all_original61_edits_retained=True,cumulative71_edits_replayed=True')
 edit('honest current-parent positive scope','Existing genuine logical_not parent only; no current copy112 actual report was fabricated or supplied.','Existing genuine copy112 parent only; no current complex-copy actual report was fabricated or supplied.')
 ast.parse(current);r=current
 for e in reversed(edits):
  assert pin(r)==e['after'];o=e['offset'];a=e['removed'].encode();b=e['inserted'].encode();assert r[o:o+len(b)]==b;r=r[:o]+a+r[o+len(b):];assert pin(r)==e['before']
 assert r==before
 put(HERE/'CHECK_UNBOUND_ORIGINAL65.py',current)
 put(HERE/'CHECKER_WHOLE_INVERSE.json',enc(dict(schema='r54.complex-copy.unbound-checker-whole-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(current),whole_utf8=current.decode()),steps=edits)))
 print(json.dumps(dict(status='PASS_UNBOUND_CHECKER_DERIVATION_ONLY',checker=pin(current),edits=len(edits))))

if __name__=='__main__':main()

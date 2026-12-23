"""Add the missing whole original binding import; keep the failed v2 intact."""
from pathlib import Path
import hashlib
import json
D=Path(__file__).resolve().parent
OUT=D/'owner-domains-source-v3'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,raw):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644)
def main():
 OUT.mkdir(exist_ok=False);basis=D/'owner-domains-source-v2'
 expected=dict(bytes=16348,sha256='4746f48b56191d2c696fd57b5b9b11037310193f6eb82b57bd88723ff0697217')
 assert pin((basis/'source-lock.json').read_bytes())==expected
 for p in sorted(basis.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(basis).as_posix();raw=p.read_bytes();put('basis-v2/'+rel,raw)
  if rel not in('source-lock.json','check.py','prepare.py'):put(rel,raw)
 binding=(D/'candidate-source-v1/original-binding.py').read_bytes()
 assert len(binding)==2773 and hashlib.sha1(b'blob 2773\0'+binding).hexdigest()=='65f44693091729c1910db91d2cb7749f6554f656'
 put('basis-constructor/binding.py',binding)
 original=(basis/'check.py').read_bytes();current=original.decode()
 old="    exec(compile(adapted,source_only.__file__,'exec',dont_inherit=True,optimize=0),source_only.__dict__)\n"
 new="    original_binding=load(HERE/'basis-constructor/binding.py',read,'retained800_whole_original_binding')\n"
 new+="    saved_binding=sys.modules.get('binding')\n    sys.modules['binding']=original_binding\n    try:\n"
 new+="        exec(compile(adapted,source_only.__file__,'exec',dont_inherit=True,optimize=0),source_only.__dict__)\n"
 new+="    finally:\n        if saved_binding is None:sys.modules.pop('binding',None)\n        else:sys.modules['binding']=saved_binding\n"
 old2="    prior=load(HERE/'basis-constructor/constructor.py',read,'retained800_complete_original_constructor_reader')\n"
 new2="    domain_raw=(json.dumps(construct,sort_keys=True,indent=2,allow_nan=False)+'\\n').encode()\n"
 new2+="    with (a.output.parent/'constructor-domain-complete-report.json').open('xb') as stream:stream.write(domain_raw)\n"
 new2+="    print(json.dumps(dict(stage='all27_complete_current_constructor_domains',status='PASS_SOURCE_DOMAIN_ONLY',complete_report=pin(domain_raw))),flush=True)\n"+old2
 edits=[dict(label='load-entire-original-binding-for-original-transition-import',old=old,new=new),
        dict(label='persist-complete-constructor-domain-before-original-transition',old=old2,new=new2)]
 for e in edits:
  assert current.count(e['old'])==1;current=current.replace(e['old'],e['new'],1)
 changed=current.encode()
 for e in reversed(edits):
  assert current.count(e['new'])==1;current=current.replace(e['new'],e['old'],1)
 assert current.encode()==original
 put('check.py',changed)
 put('successor-v3-inverse.json',enc(dict(schema='heptatorch.original35.retained800-owner-source-check-inverse.v3',
  original=pin(original),candidate=pin(changed),edits=edits,whole_inverse_exact=True,
  original_binding=pin(binding),whole_original_transition_unchanged=True,
  entire_failed_v2_preserved=True,all_original_numerical_assertions_unchanged=True)))
 put('prepare.py',Path(__file__).read_bytes())
 rows=[]
 for p in sorted(OUT.rglob('*')):
  if p.is_file():rows.append(dict(path=p.relative_to(OUT).as_posix(),**pin(p.read_bytes()),mode=0o644))
 lock=enc(dict(schema='heptatorch.original35.retained800-owner-domain-source-lock.v3',files=rows,
  whole_failed_v2_preserved=True,source_only=True,actual_complete_source_functions=3632,canonical_source_functions=800,
  all_original99_FE_selected_functions=True,all_original27_constructor_bodies=True,
  actual_native_executed=False,Torch_executed=False,numerical_qualification_transferred=False))
 put('source-lock.json',lock);print(json.dumps(dict(path=str(OUT),files=len(rows)+1,source_lock=pin(lock)),sort_keys=True))
if __name__=='__main__':main()

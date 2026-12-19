from pathlib import Path
import ast,hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
OLD=ROOT/'package-v7'
NEW=ROOT/'package-v8-joint3837'
J=ROOT/'joint3837-admission-preparation-v1/package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,b):
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644)
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
old=(OLD/'run.py').read_bytes();text=old.decode();edits=[]
def edit(a,b):
 global text
 assert text.count(a)==1,(a[:80],text.count(a));text=text.replace(a,b,1);edits.append(dict(before=a,after=b))
edit("previous=(HERE/'basis-run-v6.py').read_bytes();d=json.loads((HERE/'runtime-binding-inverse.json').read_bytes());new=(HERE/'run.py').read_bytes()","previous=(HERE/'basis-run-v6.py').read_bytes();d=json.loads((HERE/'runtime-binding-inverse.json').read_bytes());new=(HERE/'basis-run-v7.py').read_bytes()")
anchor=" W.need(text.encode()==previous,'entire current runtime binding reverse')\n return lock\n"
extension=""" W.need(text.encode()==previous,'entire current runtime binding reverse')
 previous=(HERE/'basis-run-v7.py').read_bytes();d=json.loads((HERE/'joint-runtime-inverse.json').read_bytes());new=(HERE/'run.py').read_bytes()
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'entire original84 and new3837 binding pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one full3837 binding forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole3837 binding forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one full3837 binding reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole original84 binding reverse')
 old_binding=(HERE/'basis-runtime-admission-inputs-v7.json').read_bytes();new_binding=(HERE/'runtime-admission-inputs.json').read_bytes();q=json.loads((HERE/'joint-input-binding-inverse.json').read_bytes())
 W.need(pin(old_binding)==q['original']and pin(new_binding)==q['derived']and old_binding.decode().replace(q['before'],q['after'],1)==new_binding.decode()and new_binding.decode().replace(q['after'],q['before'],1)==old_binding.decode(),'entire runtime input binding forward/reverse')
 return lock
"""
edit(anchor,extension)
edit(" current=read(a.source_root/'aggregate.hepta',binding['source']);historical=read(a.source_root/'metadata3815/aggregate.hepta')", """ W.need(binding['aggregate_relative']=='grafted/aggregate.hepta','explicit actual3837 aggregate path')
 current=read(a.source_root/binding['aggregate_relative'],binding['source'])
 source_argv=admitted['complete3837_source_capacity_evidence']['complete_source_phase_request']['argv'];source_args=dict(zip(source_argv[5::2],source_argv[6::2]));parent_root=Path(source_args['--parent-source-root'])
 parent=read(parent_root/'aggregate.hepta',admitted['original_parent_admission']['source']);historical=read(parent_root/'metadata3815/aggregate.hepta')
 before_reshape=read(a.source_package/'reshape/before-to_command.hepta');after_reshape=read(a.source_package/'reshape/to_command.hepta');before_fill=read(a.source_package/'fill/before-admit.hepta');after_fill=read(a.source_package/'fill/admit.hepta');new_helper=read(a.source_package/'fill/f32savedfill3836_metadata.hepta')
 W.need(current.endswith(new_helper)and current.count(after_fill)==current.count(after_reshape)==1 and current[:-len(new_helper)].replace(after_fill,before_fill,1).replace(after_reshape,before_reshape,1)==parent,'whole new3837 to unchanged3836 source inverse')""")
edit(" now=bodies(current);old=bodies(historical);W.need(len(now)==3836,'entire current function population')", " now=bodies(current);prior=bodies(parent);old=bodies(historical);W.need(len(now)==3837 and len(prior)==3836 and set(now)-set(prior)=={'f32savedfill3836_metadata'}and {n for n in prior if prior[n]!=now[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit'},'entire current3837 and parent3836 function populations')")
edit("  selected=json.loads((HERE/filename).read_bytes());actual=old if filename=='selected-source.json'else now", "  selected=json.loads((HERE/filename).read_bytes());actual=old if filename=='selected-source.json'else prior")
edit("  selected_proof[filename]=dict(functions=len(selected),actual_source=pin(historical if filename=='selected-source.json'else current),historical_parent_only=filename=='selected-source.json')", "  selected_proof[filename]=dict(functions=len(selected),actual_source=pin(historical if filename=='selected-source.json'else parent),historical_parent_only=True,current3837_bound_by_complete_two_target_inverse=True)")
new=text.encode();ast.parse(new);reverse=text
for e in reversed(edits):assert reverse.count(e['after'])==1;reverse=reverse.replace(e['after'],e['before'],1)
assert reverse.encode()==old
o=ast.parse(old);n=ast.parse(new);same=[]
for item in o.body:
 if isinstance(item,(ast.FunctionDef,ast.ClassDef))and item.name not in('source','main'):
  after=next(q for q in n.body if type(q)is type(item)and q.name==item.name)
  assert ast.get_source_segment(old.decode(),item)==ast.get_source_segment(new.decode(),after),item.name;same.append(item.name)
NEW.mkdir(exist_ok=False)
for p in OLD.iterdir():
 if p.is_file()and p.name not in('run.py','runtime-admission-inputs.json','source-lock.json'):save(NEW/p.name,p.read_bytes())
save(NEW/'basis-run-v7.py',old);save(NEW/'run.py',new)
oldbinding=(OLD/'runtime-admission-inputs.json').read_bytes();b=json.loads(oldbinding)
b.update(schema='heptatorch.ad84.exact-joint3837-admission-inputs.v1',fixed_ref='95fd3534fcfc9a68998df4cd5c4955f9e96ffe69',upstream_manifest=dict(path='tools/current_runtime/joint3837_fill_reshape_v1/evidence/admission-prepared-v1/publication-manifest.json',bytes=8650,sha256='f801353cf2df255eed0a3700e5e22e6d6579d9f2028e74bf5f06e2a7da5850ed'),source=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323'),native=dict(bytes=13361152,sha256='c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25'),aggregate_relative='grafted/aggregate.hepta')
b['files']=[dict(path=p.relative_to(J).as_posix(),**pin(p.read_bytes()),mode=0o644)for p in sorted(J.rglob('*'))if p.is_file()];assert len(b['files'])==16
for d in b['whole_inverses']:
 for key in('before_file','after_file','derivation_file'):d[key]='basis-admission-v4/'+d[key]
b['whole_inverses'].append(dict(before_file='basis-admission-v4/admission.py',after_file='admission.py',derivation_file='admission-inverse.json'))
newbinding=js(b);save(NEW/'runtime-admission-inputs.json',newbinding);save(NEW/'basis-runtime-admission-inputs-v7.json',oldbinding)
save(NEW/'joint-input-binding-inverse.json',js(dict(original=pin(oldbinding),derived=pin(newbinding),before=oldbinding.decode(),after=newbinding.decode(),all_original_reference_and_comparison_pins_preserved=True)))
save(NEW/'joint-runtime-inverse.json',js(dict(schema='heptatorch.ad84.joint3837-runtime-binding-whole-inverse.v1',before=pin(old),after=pin(new),edits=edits,unchanged_complete_observer_functions=same,original_cases_reference_snapshot_fields_and_comparison_unchanged=True)))
rows=[dict(path=p.name,**pin(p.read_bytes()),mode=0o644)for p in sorted(NEW.iterdir())if p.is_file()];assert len(rows)==23
save(NEW/'source-lock.json',js(dict(schema='heptatorch.ad84.joint3837-observer-source-lock.v1',files=rows)))
print(json.dumps(dict(status='PASS_COMPLETE_OBSERVER_SOURCE_FORWARD_REVERSE_ONLY',files=24,run=pin(new),edits=len(edits),unchanged_functions=same,native_executed=False),sort_keys=True))

#!/usr/bin/env python3
"""Derive the unchanged original84 observer's complete3838 runtime binding."""
from pathlib import Path
import argparse,ast,hashlib,json,os,stat
HERE=Path(__file__).resolve().parent
ORIGINAL=dict(bytes=20305,sha256='865308357ef65245b7e550dbf655b7e55b1ef26845b8619635890c8a7de1099b')
NATIVE=dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis-observer',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--binding-file',type=Path);a=p.parse_args();base=a.basis_observer
 lock=json.loads((base/'source-lock.json').read_bytes());need(len(lock['files'])==23 and{q.relative_to(base).as_posix()for q in base.rglob('*')if q.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'entire original24 observer source closure')
 files={}
 for row in lock['files']:
  q=base/row['path'];b=q.read_bytes();s=q.lstat();need(stat.S_ISREG(s.st_mode)and not q.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'complete original source '+row['path']);files[row['path']]=b
 old=files['run.py'];need(pin(old)==ORIGINAL,'entire original3837 observer');text=old.decode();edits=[]
 def edit(before,after):
  nonlocal text
  need(text.count(before)==1,'one complete forward binding edit');text=text.replace(before,after,1);edits.append(dict(before=before,after=after))
 edit("previous=(HERE/'basis-run-v7.py').read_bytes();d=json.loads((HERE/'joint-runtime-inverse.json').read_bytes());new=(HERE/'run.py').read_bytes()","previous=(HERE/'basis-run-v7.py').read_bytes();d=json.loads((HERE/'joint-runtime-inverse.json').read_bytes());new=(HERE/'basis-run-v8.py').read_bytes()")
 edit("old_binding=(HERE/'basis-runtime-admission-inputs-v7.json').read_bytes();new_binding=(HERE/'runtime-admission-inputs.json').read_bytes();q=json.loads((HERE/'joint-input-binding-inverse.json').read_bytes())","old_binding=(HERE/'basis-runtime-admission-inputs-v7.json').read_bytes();new_binding=(HERE/'basis-runtime-admission-inputs-v8.json').read_bytes();q=json.loads((HERE/'joint-input-binding-inverse.json').read_bytes())")
 anchor=' return lock\ndef analytic('
 extra=""" previous=(HERE/'basis-run-v8.py').read_bytes();new=(HERE/'run.py').read_bytes();d=json.loads((HERE/'incoming-runtime-inverse.json').read_bytes())
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'whole original84 and incoming3838 runtime pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one whole incoming runtime forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole incoming3838 forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one whole incoming runtime reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole original3837 observer recovered')
 old_binding=(HERE/'basis-runtime-admission-inputs-v8.json').read_bytes();new_binding=(HERE/'runtime-admission-inputs.json').read_bytes();q=json.loads((HERE/'incoming-input-binding-inverse.json').read_bytes())
 W.need(pin(old_binding)==q['original']and pin(new_binding)==q['derived']and old_binding==q['before'].encode()and new_binding==q['after'].encode(),'whole old and new input bindings preserved')
 W.need(old_binding.decode().replace(q['before'],q['after'],1)==new_binding.decode()and new_binding.decode().replace(q['after'],q['before'],1)==old_binding.decode(),'whole input binding forward and reverse')
 return lock
def analytic("""
 edit(anchor,extra)
 edit("binding=json.loads((HERE/'runtime-admission-inputs.json').read_bytes());aroot=a.admission_package.resolve(strict=True)","binding=json.loads((HERE/'runtime-admission-inputs.json').read_bytes());W.need(binding.get('ready')is True,'complete actual3838 admission binding is required');aroot=a.admission_package.resolve(strict=True)")
 start=text.index(" W.need(binding['aggregate_relative']=='grafted/aggregate.hepta'")
 stop=text.index(' def bodies(raw):',start)
 before=text[start:stop]
 after=" B=module(HERE/'source_binding.py','public84_complete3838_source_projection_binding')\n current,parent,historical,incoming_source_proof=B.bind(a,read,admitted,binding)\n"
 edit(before,after)
 edit("now=bodies(current);prior=bodies(parent);old=bodies(historical);W.need(len(now)==3837 and len(prior)==3836 and set(now)-set(prior)=={'f32savedfill3836_metadata'}and {n for n in prior if prior[n]!=now[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit'},'entire current3837 and parent3836 function populations')","now=bodies(current);prior=bodies(parent);old=bodies(historical);W.need(len(now)==3838 and len(prior)==3836 and set(now)-set(prior)=={'f32savedfill3836_metadata','f32savedfill3838_incoming_valid'}and {n for n in prior if prior[n]!=now[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit'},'entire current3838 and parent3836 function populations')")
 edit(' selected_proof={}\n',' selected_proof={"complete3838_source_projections":incoming_source_proof}\n')
 edit('current3837_bound_by_complete_two_target_inverse=True','current3838_bound_by_both_complete_parent_inverses=True')
 current=text.encode();ast.parse(current);value=text
 for e in reversed(edits):need(value.count(e['after'])==1,'whole reverse occurrence');value=value.replace(e['after'],e['before'],1)
 need(value.encode()==old,'complete original source recovered')
 names=['module','pin','decode_response','Refusal','Session','analytic','genuine_leaf_view','ancestor_observations','observe']
 trees=[ast.parse(x)for x in(old,current)];unchanged=[]
 for name in names:
  nodes=[next(n for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)for t in trees]
  pieces=[ast.get_source_segment(x.decode(),n).encode()for x,n in zip((old,current),nodes)];need(pieces[0]==pieces[1]and ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'entire unchanged ordinary observer '+name);unchanged.append(dict(name=name,**pin(pieces[0])))
 oldbinding=files['runtime-admission-inputs.json']
 if a.binding_file is None:
  binding=dict(schema='heptatorch.ad84.exact3838-admission-inputs.v1',ready=False,source=SOURCE,native=NATIVE,aggregate_relative='joint3838/aggregate.hepta',files=[],whole_inverses=[],provenance={},reference_reexecuted=False,comparison_changed=False,reason='Actual source and paired image exist; complete portable physical J package has not yet been frozen.')
 else:
  binding=json.loads(a.binding_file.read_bytes());need(binding.get('ready')is True and binding['source']==SOURCE and binding['native']==NATIVE and binding['files']and binding['whole_inverses'],'actual complete pinned admission required')
 newbinding=encode(binding)
 files.update({'run.py':current,'basis-run-v8.py':old,'basis-runtime-admission-inputs-v8.json':oldbinding,'runtime-admission-inputs.json':newbinding,'source_binding.py':(HERE/'source_binding.py').read_bytes(),'incoming-runtime-inverse.json':encode(dict(schema='heptatorch.ad84.incoming3838-runtime-whole-inverse.v1',before=pin(old),after=pin(current),edits=edits,unchanged_complete_observer_functions=unchanged,original_cases_reference_snapshot_fields_and_comparison_unchanged=True)),'incoming-input-binding-inverse.json':encode(dict(schema='heptatorch.ad84.incoming3838-input-binding-whole-inverse.v1',original=pin(oldbinding),derived=pin(newbinding),before=oldbinding.decode(),after=newbinding.decode()))})
 derived=copy_lock=dict(lock);derived['files']=[dict(path=n,**pin(b))for n,b in sorted(files.items())];files['source-lock.json']=encode(derived)
 a.output.mkdir(parents=True,exist_ok=False)
 for name,b in files.items():
  q=a.output/name
  with q.open('xb')as f:f.write(b)
  q.chmod(0o644);need(q.read_bytes()==b,'whole derived file readback')
 report=dict(status='PASS_WHOLE_OBSERVER_BINDING_DERIVATION_ONLY',original=ORIGINAL,derived=pin(current),whole_inverse_edits=len(edits),files=len(files),whole_unchanged_observer_functions=unchanged,original_cases=pin(files['cases.json']),source_binding=pin(files['source_binding.py']),actual_runtime_binding_ready=binding['ready'],native_executed=False,Torch_executed=False,original84_qualified=False)
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

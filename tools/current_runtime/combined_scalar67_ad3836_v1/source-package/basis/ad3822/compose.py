#!/usr/bin/env python3
"""Compose genuine F64 leaf-view AD from the complete immutable 3815 image."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def rename(b,n):return re.sub(rb'^fn \w+\(',b'fn '+n.encode()+b'(',b,count=1)
def definitions(raw):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
 need(len(rows)==len({m[1]for m in rows}),'unique complete functions')
 return {m[1].decode():m[0]for m in rows}
def closed():
 lock=json.loads((HERE/'source-lock.json').read_bytes())
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source symlinks')
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'closed complete source package')
 for r in lock['files']:
  p=HERE/r['path'];need(pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&511==420,'whole source and original0644 mode')
 for basis,derived,record in [(HERE/'basis-compose-v1.py',HERE/'compose.py',HERE/'composer-inverse.json')]:
  original=basis.read_bytes();actual=derived.read_bytes();change=json.loads(record.read_bytes())
  need(pin(original)==change['before'] and pin(actual)==change['after'],'whole composer inverse identities')
  forward=original
  for e in change['edits']:
   a=e['before'].encode();b=e['after'].encode();need(forward.count(a)==1,'whole composer forward count');forward=forward.replace(a,b)
  need(forward==actual,'whole composer forward')
  for e in reversed(change['edits']):
   a=e['before'].encode();b=e['after'].encode();need(forward.count(b)==1,'whole composer inverse count');forward=forward.replace(b,a)
  need(forward==original,'whole composer reverse')
 change=json.loads((HERE/'audit-inverse.json').read_bytes());original=(HERE/'originals/f64_dtype_audit.hepta').read_bytes();actual=definitions((HERE/'kernels.hepta').read_bytes())['f64_dtype_audit']
 need(pin(original)==change['before'] and pin(actual)==change['after'],'whole audit inverse identities')
 for e in change['edits']:
  a=e['before'].encode();b=e['after'].encode();need(original.count(a)==1 and actual.count(b)==1,'whole audit edit count');need(original.replace(a,b)==actual and actual.replace(b,a)==original,'whole audit forward and reverse')
 return lock
def derive(parent,kernels,lock):
 need(pin(parent)==lock['parent'],'complete physical 3815 parent')
 old=definitions(parent);delta=definitions(kernels)
 need(len(old)==lock['parent_functions']==3815,'whole parent census')
 changed=set(lock['changed']);added=set(lock['added'])
 need(set(delta)==changed|added and not added&set(old),'exact new function and target sets')
 need(kernels==b''.join(delta.values()),'complete kernel separator grammar')
 for n,r in lock['changed'].items():
  need(pin(old[n])==r['before']and pin(delta[n])==r['after'],'whole prior and replacement bodies')
  need(pin(delta[r['alias']])==r['alias_pin']and rename(delta[r['alias']],n)==old[n],'complete original function retained under declaration-only alias')
 for n,p in lock['added'].items():need(pin(delta[n])==p,'all new full bodies fixed')
 for n,p in lock['preserved'].items():need(pin(old[n])==p,'existing Saved/version/geometry bodies fixed')
 header=parent[:parent.index(b'fn ')]
 out=header+b''.join(delta.get(n,b)for n,b in old.items())+b''.join(delta[n]for n in delta if n in added)
 current=definitions(out)
 need(len(current)==lock['functions']==3822 and set(current)==set(old)|added,'whole candidate census')
 need(all(current[n]==b for n,b in old.items()if n not in changed),'all3810 unrelated old bodies unchanged')
 for n,p in lock['preserved'].items():need(pin(current[n])==p,'all Saved/version/geometry bodies remain original')
 restored=header+b''.join(rename(current[lock['changed'][n]['alias']],n)if n in changed else current[n]for n in old)
 need(restored==parent,'whole parent inverse from actual candidate aliases')
 audit_alias='f64leafviewad_previous_dtype_audit_v2'
 prior=header+b''.join(rename(current[audit_alias],'f64_dtype_audit')if n=='f64_dtype_audit'else v for n,v in current.items()if n!=audit_alias)
 need(pin(prior)==lock['previous_candidate'],'whole previous3821 candidate inverse')
 return out,old,current
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent-root','admission-package','build-basis','basis14','ancestor','basis-source','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();closed();need(not a.output.exists(),'fresh source output')
 inputs={}
 def read(p,wanted=None):
  need(p.is_file()and not p.is_symlink(),'actual regular input')
  raw=p.read_bytes()
  if wanted is not None:need(pin(raw)==wanted,'complete expected input')
  record=dict(**pin(raw),mode=p.stat().st_mode&511);key=str(p.resolve())
  if key in inputs:need(inputs[key]==record,'same physical input throughout')
  inputs[key]=record;return raw
 A=load(a.admission_package/'image_admission.py','f64leafviewad_complete3815_admission')
 admitted=A.admit(a.parent_root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,a.ancestor.resolve(),a.basis_source.resolve())
 parent=read(a.parent_root/'source-v1/aggregate.hepta')
 kernels=read(HERE/'kernels.hepta');lock=json.loads(read(HERE/'graft-lock.json'))
 source,old,current=derive(parent,kernels,lock)
 M=load(a.parent_root/'source-package/compose.py','f64leafviewad_old3815_composer')
 checkers=a.parent_root/'source-package/checkers'
 D=M.module(checkers/'basis-dense-builder.py','f64leafviewad_original_dense')
 C=M.module(checkers/'basis-source-checker.py','f64leafviewad_original_source')
 S=M.module(checkers/'basis-ssa-slot-checker.py','f64leafviewad_original_ssa')
 parsed=D.parse_source(source)['definitions'];need(parsed==current,'complete original parser')
 for n,b in parsed.items():C.check_function(n,b)
 slots=S.inspect_source(source,D)
 arities={n:len(m[1].split(b','))if m[1]else 0 for n,b in current.items()for m in [re.match(rb'^fn \w+\(([^)]*)\)',b)]}
 calls={};count=0
 for n,b in current.items():
  calls[n]=[]
  for m in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',b):
   callee=m[2].decode();arity=len(m[1].split(b','))if m[1]else 0
   if callee in current:need(arity==arities[callee],'complete call ABI');calls[n].append(callee)
   count+=1
 sys.setrecursionlimit(10000);grey=set();black=set()
 def visit(n):
  need(n not in grey,'complete call DAG')
  if n in black:return
  grey.add(n)
  for callee in calls[n]:visit(callee)
  grey.remove(n);black.add(n)
 for n in current:visit(n)
 controls=[]
 bads=[
 ('guard-replaced-by-geometry',kernels.replace(b'"function":"f64leafview_valid_v1"',b'"function":"f64ad_geometry"',1)),
 ('kernel-capacity-increased',kernels.replace(b'original_bound:u64 = const() {"value":256}',b'original_bound:u64 = const() {"value":257}',1)),
 ('requires-selection-removed',kernels.replace(b'compare.eq(requires,required_one)',b'compare.eq(required_one,required_one)',1)),
 ('original-alias-removed',kernels.replace(current['f64leafviewad_previous_node_valid_v1'],b'',1)),
 ('extra-function',kernels+current['f64leafviewad_selected_v1']),
 ('original-clone-changed',kernels.replace(b'"function":"f64clonejoin_construct"',b'"function":"f64clonejoin_previous_clone"',1))]
 bads.extend([
 ('audit-guard-removed',kernels.replace(b'branch leaf_view_ok next(leaf_view_s,leaf_view_index) invalid()',b'jump next(leaf_view_s,leaf_view_index)',1)),
 ('audit-predicate-weakened',kernels.replace(b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafviewad_requires_v1"}',b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64ad_geometry"}',1))])
 for label,bad in bads:
  need(bad!=kernels,'actual mutation control')
  try:derive(parent,bad,lock)
  except Exception as e:controls.append(dict(name=label,rejected=True,error=str(e)))
  else:raise ValueError('accepted corrupted source '+label)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'aggregate.hepta').write_bytes(source);(a.output/'aggregate.hepta').chmod(0o644)
 report=dict(schema='heptatorch.f64-leaf-view-ad3822.source.v2',status='PASS_COMPLETE_SOURCE_AND_GENUINE_LEAF_VIEW_AD_DOMAIN',parent=pin(parent),source=pin(source),functions=len(current),changed_functions=lock['changed'],new_functions=lock['added'],preserved=lock['preserved'],unchanged_parent_functions=len(old)-len(lock['changed']),whole_parent_inverse=True,whole_previous_candidate_inverse=lock['previous_candidate'],complete_original_image_admission=admitted,highest_ssa_slot=max(x['highest_ssa_slot']for x in slots),calls=count,complete_call_DAG=True,negative_controls=controls,domain=lock['domain'],inputs=inputs,native_executed=False,Torch_executed=False,numerical_qualified=False,original_owner_tables_qualified=False,original35_qualified=False)
 for path,r in inputs.items():
  p=Path(path);need(p.is_file()and not p.is_symlink()and pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&511==r['mode'],'complete inputs bytes/mode rechecked')
 closed();report['whole_inputs_rechecked']=True
 (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');(a.output/'source-admission.json').chmod(0o644)
 print(json.dumps({k:report[k]for k in('status','source','functions','unchanged_parent_functions','highest_ssa_slot','whole_parent_inverse')},sort_keys=True))
if __name__=='__main__':main()

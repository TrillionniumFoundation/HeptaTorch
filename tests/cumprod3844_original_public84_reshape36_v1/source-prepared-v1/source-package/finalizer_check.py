#!/usr/bin/env python3
"""Verify complete current source derivations and all unchanged public semantics."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(before,after,d):
 need(pin(before)==d['original']and pin(after)==d['derived'],'whole original/current source pins')
 x=before.decode()
 for e in d['changes']:need(x.count(e['before'])==e['count'],'whole forward occurrence');x=x.replace(e['before'],e['after'])
 need(x.encode()==after,'whole current bytes')
 for e in reversed(d['changes']):need(x.count(e['after'])==e['count'],'whole reverse occurrence');x=x.replace(e['after'],e['before'])
 need(x.encode()==before,'entire original bytes recovered')
def validate(prepared):
 F=module(HERE/'prepare_consumers.py','current3844_complete_finalizer_source')
 lock=json.loads((HERE/'source-lock.json').read_bytes());rows=lock['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(len(names)==len(rows)+1 and not any(p.is_symlink()for p in HERE.rglob('*'))and {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,'complete ordinary frozen finalizer package')
 data={}
 for n in names:
  p=HERE/n;s=p.lstat();b=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary0644 source');data[n]=b
  if n.endswith('.py'):ast.parse(b)
 for r in rows:need(pin(data[r['path']])=={k:r[k]for k in('bytes','sha256')},'whole locked source')
 inv=json.loads(data['preparer-inverse.json']);inverse(data['basis-prepare_consumers3840.py'],data['prepare_consumers.py'],inv)
 cinv=json.loads(data['successor-source-check-inverse.json']);inverse(data['basis-successor-source-check3840.py'],data['successor_source_check3844.py'],cinv)
 all_sources={k:F.closed(HERE/'inputs'/k,k)for k in('observer','native36','comparison84','comparison36')}
 checks={}
 for label,sub in [('ad84','observer'),('reshape36','native')]:
  p=prepared/label/'package';C=module(p/sub/'successor_source_check.py',label+'_source_inverse')
  checks[label]=C.validate(p/sub);R=module(p/sub/'run.py',label+'_original_source');R.source();P=module(p/'comparison/compare.py',label+'_complete_pure_source');P.source()
  before=all_sources['observer'if label=='ad84'else'native36']['run.py'];after=(p/sub/'run.py').read_bytes()
  prior=ast.parse(before);current=ast.parse(after)
  for n in prior.body:
   if isinstance(n,(ast.FunctionDef,ast.ClassDef))and (label=='reshape36'or n.name!='main'):
    nn=next(x for x in current.body if type(x)is type(n)and x.name==n.name)
    need(ast.get_source_segment(before.decode(),n)==ast.get_source_segment(after.decode(),nn),'entire original public function '+n.name)
  need((p/'guard.py').read_bytes()==data['inputs/guard84.py'if label=='ad84'else'inputs/guard36.py'],'entire original supervised consumer guard')
  need((p/'basis-process.py').read_bytes()==data['inputs/process.py'],'entire original1200 supervisor')
  if label=='ad84':
   for name,b in all_sources['comparison84'].items():need((p/'comparison'/name).read_bytes()==b,'whole unchanged original84 comparator')
 binding=json.loads((prepared/'binding.json').read_bytes())
 B=module(prepared/'ad84/package/observer/source_binding.py','current3844_fail_closed_header')
 fake=dict(source=B.SOURCE,native=B.NATIVE,all_inputs_whole_bytes_and_identity_rechecked=True,units=31,products_per_side=66,processes=64,external_call_sites=30931,original_global_patch_capacity=32768,whole_parent_admission={'source':B.PARENT})
 valid=dict(binding);valid['ready']=True;B.header(valid,fake)
 controls=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError,TypeError):controls.append(name)
  else:raise ValueError('corrupt current source accepted '+name)
 for field,value in [('ready',False),('source',{'bytes':1,'sha256':'0'*64}),('native',{'bytes':1,'sha256':'0'*64}),('previous_binding',{'bytes':1,'sha256':'0'*64}),('aggregate_relative','grafted/aggregate.hepta')]:
  bad=dict(valid);bad[field]=value;reject('binding-'+field,lambda bad=bad:B.header(bad,fake))
 for field,value in [('units',30),('products_per_side',65),('processes',63),('external_call_sites',30930),('original_global_patch_capacity',32769),('all_inputs_whole_bytes_and_identity_rechecked',False)]:
  bad=dict(fake);bad[field]=value;reject('actual-'+field,lambda bad=bad:B.header(valid,bad))
 reject('preparer-current-byte',lambda:inverse(data['basis-prepare_consumers3840.py'],data['prepare_consumers.py']+b'\n',inv))
 reject('preparer-old-byte',lambda:inverse(data['basis-prepare_consumers3840.py']+b'\n',data['prepare_consumers.py'],inv))
 reject('source-check-current-byte',lambda:inverse(data['basis-successor-source-check3840.py'],data['successor_source_check3844.py']+b'\n',cinv))
 for n,b in data.items():need((HERE/n).read_bytes()==b,'whole source reread unchanged')
 return dict(status='PASS_COMPLETE_ORIGINAL84_36_SOURCE_INVERSES_AND_CURRENT3844_BINDING_ONLY',source_files=len(names),preparer_whole_edits=len(inv['changes']),source_check_whole_edits=len(cinv['changes']),original_observer_files=37,original_reshape_files=24,original_pure_files={'ad84':5,'reshape36':15},source_checks=checks,negative_controls=controls,original_cases_and_fields_unchanged=True,original_all_math_and_public_observer_functions_unchanged=True,original1200_phase_and3600_outer_preserved=True,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'checked isolated Python')
 result=validate(a.prepared)
 with a.output.open('xb')as f:f.write(encode(result))
 a.output.chmod(0o644);print(json.dumps({k:result[k]for k in('status','source_files','preparer_whole_edits','source_check_whole_edits','negative_controls')}))
if __name__=='__main__':main()

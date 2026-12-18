#!/usr/bin/env python3
"""Admit the complete independent supplement and unchanged full192 basis."""
from pathlib import Path
import argparse,ast,hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def inverse(original,derived,record):
 need(pin(original)==record['original'] and pin(derived)==record['derived'],'full inverse endpoints')
 f=original.decode();r=derived.decode()
 for e in record['changes']:
  need(f.count(e['before'])==e['count'],'forward exact occurrence');f=f.replace(e['before'],e['after'])
 for e in reversed(record['changes']):
  need(r.count(e['after'])==e['count'],'reverse exact occurrence');r=r.replace(e['after'],e['before'])
 need(f.encode()==derived and r.encode()==original,'whole-file forward and inverse')
def literal(raw,name):
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):return ast.literal_eval(n.value)
 raise ValueError('missing full literal '+name)
def function(raw,name):
 tree=ast.parse(raw)
 for n in tree.body:
  if isinstance(n,ast.FunctionDef) and n.name==name:return ast.dump(n,include_attributes=False)
 raise ValueError('missing full function '+name)
def check(files):
 lock=json.loads(files['source-lock.json']);need(set(files)==set(lock['files'])|{'source-lock.json'},'entire supplemental source population')
 for name,want in lock['files'].items():need(pin(files[name])==want,'whole file '+name)
 proof=json.loads(files['derivations.json']);need(len(proof['records'])==7 and proof['candidate_ready'] is False,'all complete new inverses and pending candidate')
 for label,originals in proof['original_packages'].items():
  for name,want in originals.items():need(pin(files['basis/'+label+'/'+name])==want,'complete original basis')
 need(pin(files['basis/reference/source-index.json'])==dict(bytes=2732,sha256='51b02fa4e89b01a63e66244285ebaa0407e65996cb578ef8fdf00e9ca86634f9'),'fixed original reference index')
 need(pin(files['basis/native/native-source-manifest.json'])==dict(bytes=3184,sha256='91ff71310ff559e24ba34d44d94136e1da76af451c7220eb8ddee90cab8737c2'),'fixed original native index')
 for r in proof['records']:inverse(files[r['original_path']],files[r['derived_path']],r)
 ref={p.removeprefix('reference/'):b for p,b in files.items() if p.startswith('reference/')}
 ns={'__name__':'same_parent_source','__file__':str(HERE/'reference/check_reference.py')};exec(compile(ref['check_reference.py'],'check_reference.py','exec'),ns)
 reference=ns['check'](ref);need(reference['cases']==63,'full reference source gate')
 for path in ('native/native.py','native/run_native.py','pure/compare.py'):need(literal(files[path],'CANDIDATE_READY') is False,'pending candidate cannot execute')
 for name in ('SOURCE','NATIVE'):
  need(literal(files['native/native.py'],name)==literal(files['basis/native/native.py'],name)==literal(files['pure/compare.py'],name),'historical image retained only behind pending gate')
 for name in ('LIMITS','BAD','RESOURCE','SUPERVISOR'):
  need(literal(files['native/run_native.py'],name)==literal(files['basis/native/run_native.py'],name),'entire unchanged original resource '+name)
 for name in ('read','frames','pin'):
  need(function(files['pure/compare.py'],name)==function(files['basis/pure/compare.py'],name),'whole original comparison helper '+name)
 need(files['native/cases.json']==files['reference/cases.json'],'one frozen supplement')
 original=json.loads(files['basis/reference/cases.json']);plan=json.loads(files['reference/cases.json'])
 need(len(original['cases'])==192 and original['expected_snapshot_count']==1680 and plan['comparison_policy']==original['comparison_policy'],'original complete192 preserved')
 for folder,index in [('native','native-source-manifest.json'),('reference','source-index.json')]:
  m=json.loads(files[folder+'/'+index]);names={p[len(folder)+1:] for p in files if p.startswith(folder+'/')}
  need(names==set(m['files'])|{index},'exact complete consumer package')
  for name,want in m['files'].items():need(pin(files[folder+'/'+name])==want,'complete consumer input')
 need(literal(files['pure/compare.py'],'REF_MANIFEST')==pin(files['reference/source-index.json']) and literal(files['pure/compare.py'],'NATIVE_MANIFEST')==pin(files['native/native-source-manifest.json']),'complete comparer source binding')
 native=files['native/native.py'].decode()
 need("x=make(spec['input']);target=x;" in native and 'target=make(' not in native,'same handle native case')
 need("row['input_handles']=dict(input=x,target=target)" in native and "if token not in owned:owned.append(token)" in native,'actual public aliases and single release ownership')
 need("n.one((60121,1,1,x,target,spec['reduction'],0,0))" in native and "n.one((57,loss,seed,int(cycle['retain_graph'])))" in native,'same ordinary MSE/backward commands')
 wire=files['native/public_wire.py'].decode()
 need('self.one((147,1,1,Payload(geometry),len(geometry),Payload(raw),len(raw),0))' in wire and 'self.one((90,token,flag))' in wire,'ordinary strided constructor and same-handle requires_grad')
 for label in ('native/native.py','native/public_wire.py','pure/compare.py'):
  tree=ast.parse(files[label]);imports=set()
  for n in ast.walk(tree):
   if isinstance(n,ast.Import):imports.update(a.name.split('.')[0] for a in n.names)
   if isinstance(n,ast.ImportFrom):imports.add((n.module or '').split('.')[0])
  need(not imports.intersection({'ctypes','torch','numpy'}) and not any(s in files[label] for s in (b'ptrace',b'process_vm_readv',b'/proc/')),'ordinary public traffic and replay only')
 for name,raw in files.items():
  if name.endswith('.py'):ast.parse(raw,filename=name)
 return dict(files=len(files),whole_new_inverses=7,reference=reference,candidate_ready=False,original192_unchanged=True,original_limits_unchanged=True,
  cases=63,cycles=126,snapshots=756,fields=9072,frames=2646,native_executed=False,Torch_executed=False,numerical_qualification=False)
def reindex(files):
 result=dict(files)
 for folder,index in [('native','native-source-manifest.json'),('reference','source-index.json')]:
  m=json.loads(result[folder+'/'+index])
  for name in m['files']:m['files'][name]=pin(result[folder+'/'+name])
  result[folder+'/'+index]=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
 lock=json.loads(result['source-lock.json'])
 for name in lock['files']:lock['files'][name]=pin(result[name])
 result['source-lock.json']=(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode();return result
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only gate')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-lock-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 files={str(f.relative_to(HERE)):f.read_bytes() for f in HERE.rglob('*') if f.is_file()}
 need(pin(files['source-lock.json'])['sha256']==a.source_lock_sha256,'explicit complete source lock')
 result=check(files);rejected=[]
 for name,path,before,after in [
  ('duplicate_native_parent','native/native.py',b"target=x;",b"target=make(spec['target']);"),
  ('double_release_alias','native/native.py',b'if token not in owned:owned.append(token)',b'owned.append(token)'),
  ('skipped_requires_grad','native/public_wire.py',b'self.one((90,token,flag))',b'self.one((90,token,0))'),
  ('wrong_factory','native/public_wire.py',b'self.one((147,1,1,',b'self.one((148,1,1,'),
  ('unadmitted_candidate','native/native.py',b'CANDIDATE_READY=False',b'CANDIDATE_READY=True'),
  ('resource_budget_drift','native/run_native.py',b"'timeout_seconds':3600",b"'timeout_seconds':7200"),
  ('weakened_exact_zero','pure/compare.py',b'lv!=0 and rv!=0 and ',b''),
  ('missing_second_edge_alias','pure/compare.py',b'native["input_handles"]["input"]==native["input_handles"]["target"]>0',b'True'),
 ]:
  bad=dict(files);need(before in bad[path],'control reaches source');bad[path]=bad[path].replace(before,after,1);bad=reindex(bad)
  try:check(bad)
  except (ValueError,AssertionError,KeyError):rejected.append(name)
  else:raise ValueError('accepted source mutation '+name)
 need(len(rejected)==8,'all complete consumer controls active')
 commands=[('original-reference',[sys.executable,'-I','-S','-B',str(HERE/'basis/reference/check_reference.py')]),
  ('original-native',[sys.executable,'-I','-S','-B',str(HERE/'basis/native/source_check.py')]),
  ('supplement-reference',[sys.executable,'-I','-S','-B',str(HERE/'reference/check_reference.py')]),
  ('reference-help',[sys.executable,'-I','-S','-B',str(HERE/'reference/run.py'),'--help']),
  ('native-help',[sys.executable,'-I','-S','-B',str(HERE/'native/run_native.py'),'--help']),
  ('compare-help',[sys.executable,'-I','-S','-B',str(HERE/'pure/compare.py'),'--help'])]
 processes=[]
 for label,argv in commands:
  c=subprocess.run(argv,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
  for channel,raw in [('stdout',c.stdout),('stderr',c.stderr)]:
   with (a.output/(label+'.'+channel)).open('xb') as f:f.write(raw)
  receipt=dict(name=label,argv=argv,exit_code=c.returncode,stdout=pin(c.stdout),stderr=pin(c.stderr));processes.append(receipt)
  need(c.returncode==0 and c.stderr==b'','actual whole source/help child '+label)
 for name,raw in files.items():need((HERE/name).read_bytes()==raw,'all complete inputs unchanged')
 result.update(status='PASS_COMPLETE_SAME_PARENT_SUPPLEMENT_SOURCE_ONLY',schema='heptatorch.mse-same-parent.source-admission.v1',
  source_lock=pin(files['source-lock.json']),negative_controls_rejected=rejected,processes=processes,all_inputs_unchanged=True)
 text=json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n'
 with (a.output/'report.json').open('x') as f:f.write(text)
 print(text,end='')
if __name__=='__main__':main()

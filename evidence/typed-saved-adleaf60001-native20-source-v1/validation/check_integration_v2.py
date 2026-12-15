#!/usr/bin/env python3
"""Source-only complete SavedADleaf60001 same-run20 interface checker."""
from pathlib import Path, PurePosixPath
import argparse, ast, hashlib, json, re, stat, subprocess, sys, types
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def jt(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def regular(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),('single-link full input',str(p)))
 b=p.read_bytes();t=p.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 need(all(getattr(s,k)==getattr(t,k)for k in fields)and len(b)==s.st_size,'stable entire source');return b
def load(p,name):
 b=regular(p);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(b,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def functions(s):
 lines=s.splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def inverse(row):
 need(pin(row['before'])==row['before_pin']and pin(row['after'])==row['after_pin'],'full inverse endpoint identities')
 a=row['before'].splitlines(keepends=True);b=row['after'].splitlines(keepends=True);f=a[:];r=b[:]
 for e in reversed(row['line_edits']):
  need(''.join(a[e['before_start']:e['before_end']])==e['before']and ''.join(b[e['after_start']:e['after_end']])==e['after'],'whole edit endpoints')
  f[e['before_start']:e['before_end']]=e['after'].splitlines(keepends=True)
  r[e['after_start']:e['after_end']]=e['before'].splitlines(keepends=True)
 need(''.join(f)==row['after']and ''.join(r)==row['before'],'complete forward/inverse')
def binding_inverse(row):
 s=row['before']
 for e in row['edits']:
  need(s.count(e['before'])==e['count'],'generated forward count');s=s.replace(e['before'],e['after'])
 need(s==row['after'],'complete generated forward')
 for e in reversed(row['edits']):
  need(s.count(e['after'])==e['count'],'generated inverse count');s=s.replace(e['after'],e['before'])
 need(s==row['before'],'complete generated inverse')
def const(s,name):
 for n in ast.parse(s).body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name:return ast.literal_eval(n.value)
 raise AssertionError(('no literal',name))
def scripts(text):
 lines=text.splitlines();out=[];i=0
 while i<len(lines):
  if lines[i]=='        run: |':
   j=i+1;body=[]
   while j<len(lines)and(not lines[j].strip()or lines[j].startswith('          ')):
    body.append(lines[j][10:]if lines[j].startswith('          ')else'');j+=1
   out.append('\n'.join(body)+'\n');i=j
  else:i+=1
 return out
def main():
 ap=argparse.ArgumentParser()
 for n in ('root','generated','repository','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated source-only checker')
 root=a.root.resolve(strict=True);g=a.generated.resolve(strict=True);repo=a.repository.resolve(strict=True);out=a.output.absolute()
 need(not out.exists()and out.parent.resolve(strict=True)==out.parent,'independent fresh source evidence');out.mkdir()
 files=json.loads(regular(g/'complete-source-files.json'));generation=json.loads(regular(g/'generation-result.json'))
 original=json.loads(regular(root/'inputs/original-inputs.json'))
 base='tools/ci/typed_saved_adleaf60001_native_v1';workflow='.github/workflows/typed-saved-adleaf60001-native20.yml'
 need(len(files)==11 and set(files)==set(generation['production']),'complete11 production')
 for n,t in files.items():need(regular(g/'files'/n)==t.encode()and pin(t)==generation['production'][n],('full generated body',n))
 whole=json.loads(regular(g/'complete-module-inverse.json'));need(len(whole)==11,'ten parent modules and workflow')
 for key,row in whole.items():
  inverse(row);n=workflow if key=='workflow'else base+'/'+key
  need(row['after']==files[n],('full output inverse',key))
  want=original['parent_workflow']if key=='workflow'else original['parent_modules'][key]
  need(row['before']==want,('actual ancestor',key))
 local=json.loads(files[base+'/whole-inverse.json'])
 for row in local['module_inverses'].values():inverse(row)
 need(local['actual_ELF']is None,'no prefilled executable')
 records=json.loads(files[base+'/original-record-sources.json'])
 need(records['native_files']==original['native']and records['pure_replay']==original['pure']['replay.py']
  and records['reader_support']==original['pure']['reader_support.py']
  and records['original_pure_whole_inverse']==original['pure']['whole-inverse.json'],'whole24native/3pure unchanged')
 need(records['comparison']==regular(root/'compare_saved_adleaf20_template.py').decode(),'strict comparator whole already actual read-only exercised')
 pair=original['formal']['tools/ci/typed_saved_adleaf60001_cold_v1/pair.py']
 pf=functions(pair);rf=functions(files[base+'/formal_rebind.py'])
 need(set(rf)==(set(pf)-{'main'})|{'inspect'},'only main becomes readonly inspect')
 helpers={n:pin(b)for n,b in pf.items()if n!='main'}
 need(all(rf[n]==pf[n]for n in helpers),'all original pair helper bodies unchanged')
 need('dump_new(output, result)'not in rf['inspect']and'whole original formal SOURCE/dual-cold pair reproduced'in rf['inspect'],'complete readonly result comparison')
 cfg=json.loads(files[base+'/derivation-config.json']);need(cfg['source']==generation['source'],'same candidate')
 lock=json.loads(files[base+'/source-lock.json'])
 need(len(lock['files'])==lock['files_count']==79 and base+'/source-lock.json'not in lock['files']and workflow not in lock['files'],'complete79 acyclic source lock')
 current={};missing=[];py=[];jsons=[]
 for rel,expected in lock['files'].items():
  need(not PurePosixPath(rel).is_absolute()and'..'not in PurePosixPath(rel).parts,'relative source')
  path=g/'files'/rel if rel in files else repo/rel
  if not path.exists():missing.append(dict(path=rel,pin=expected));continue
  raw=regular(path);need(pin(raw)==expected,('entire frozen input',rel));current[rel]=pin(raw)
  if rel.endswith('.py'):compile(raw,rel,'exec',dont_inherit=True,optimize=0);py.append(rel)
  elif rel.endswith('.json'):json.loads(raw);jsons.append(rel)
 need(missing==[dict(path='evidence/combined2044-native-v1/combined2044-complete.tar.xz',pin=dict(bytes=6960672,sha256='8891371c9f7415b4a954e619d44b635675a3c592c9fd6798ddc3e98f975dfad7',git_blob_sha1='1f1f0f3bc710ffa9ff97f6d21751c6f8dd6d2ace'))],'only explicit historical binary remains locally unread; no full79 census claim')
 need(len(current)==78,'all78 available complete sources')
 for name,row in original['official'].items():
  path='.github/workflows/typed-saved-adleaf228-reference.yml'if name=='workflow.yml'else'tools/ci/typed_saved_adleaf228_reference_v1/'+name
  need(regular(repo/path)==row['text'].encode()and pin(row['text'])=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')},('official9 unchanged',name))
 d=load(g/'files'/base/'derive.py','saved60001_actual_source_derive');dc,parents,bodies,records_meta=d.inputs()
 need(dc==cfg and parents==records,'real input binding function')
 unbound=dict(schema='heptatorch.saved_adleaf60001.original20.execution-binding.v1',state='UNBOUND',actual_elf=None,complete_receipts={},source=generation['source'])
 derived,edits=d.transform(parents,bodies,unbound);need(len(derived)==31,'actual31 source derivation')
 for row in edits:binding_inverse(row)
 stage=out/'derived-unbound';stage.mkdir();stagepins={}
 for n,s in sorted(derived.items()):
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);stagepins[n]=pin(s)
  if n.endswith('.py'):compile(s,n,'exec',dont_inherit=True,optimize=0)
 native_changed=[n for n,s in original['native'].items()if derived['native/'+n]!=s]
 need(sorted(native_changed)==['native/qualify.py','source-manifest.json'],'only native admission and manifest')
 oldq=functions(original['native']['native/qualify.py']);newq=functions(derived['native/native/qualify.py'])
 need(set(oldq)==set(newq)and all(oldq[n]==newq[n]for n in oldq if n!='bind'),'all native numerical/capture/Owner bodies unchanged')
 need(const(derived['native/native/qualify.py'],'ELF')==(None,None)and const(derived['native/native/qualify.py'],'COLD')==(None,None),'ELF and own report unbound')
 need(functions(derived['pure/replay.py'])==functions(original['pure']['replay.py']),'all pure functions unchanged')
 need(functions(derived['comparison/compare_saved_adleaf20.py'])==functions(records['comparison']),'all strict comparison functions unchanged')
 manifest=json.loads(derived['native/source-manifest.json'])
 need(manifest['actual_native']is None and manifest['files']=={n[7:]:pin(s)for n,s in derived.items()if n.startswith('native/')and n!='native/source-manifest.json'},'entire27 native source census')
 need(const(derived['pure/replay.py'],'ELF_SHA')is None and const(derived['comparison/compare_saved_adleaf20.py'],'ELF_SHA')is None,'reader image slots remain null')
 bridge=load(g/'files'/base/'admission.py','saved60001_unbound_admission');rejects=[]
 try:bridge.bind(out/'never-created-image',stage/'native/execution-binding.json')
 except AssertionError as e:
  need(str(e)=='only actual same-run SOURCE/cold can activate the native capture','first activation guard');rejects.append(str(e))
 else:raise AssertionError('UNBOUND admitted')
 try:d.verify_existing(stage)
 except AssertionError as e:
  need(str(e)=='only actual-bound execution stage','first stage guard');rejects.append(str(e))
 else:raise AssertionError('UNBOUND stage admitted')
 wf=files[workflow];sel=json.loads(regular(g/'workflow-selections.json'))
 triggers=re.findall(r'^      - (.+)
 need(triggers==sorted(set(lock['files'])|{base+'/source-lock.json',workflow})==sel['trigger_paths']and len(triggers)==81,'exact81 source/self trigger')
 need('branches: [codex/hia-native-20261210-closure]'in wf and'cancel-in-progress: false'in wf,'fixed actual branch and no cancellation')
 calls=set(re.findall(r'\$RUNNER_TEMP/typed-saved-adleaf60001-native20-ci/derived/([^"\s]+\.py)',wf))
 need(calls=={'native/run-native-supervised.py','pure/replay.py','comparison/compare_saved_adleaf20.py'}and calls<=set(derived),'every actual derived script path exists')
 shells=scripts(wf);syntax=[]
 for i,script in enumerate(shells):
  p=out/('step-'+format(i+1,'02d')+'.sh');p.write_text(script)
  run=subprocess.run(['bash','-n',str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
  rec=dict(index=i+1,source=pin(script),argv=['bash','-n',str(p)],returncode=run.returncode,stdout=run.stdout.decode(),stderr=run.stderr.decode());syntax.append(rec)
  need(run.returncode==0,('actual entire shell syntax',rec))
  if 'tools/archive_evidence.py'in script:need('--path 'not in script and'--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"'in script,'real archive CLI')
 archive_scripts=[s for s in shells if 'tools/archive_evidence.py'in s];need(len(archive_scripts)==2,'both full and compact original evidence')
 for script,key in zip(archive_scripts,('full','compact')):
  selected=re.findall(r'--include "([^"]+)"',script)
  need(selected==sel[key]and len(selected)==len(set(selected)),'complete exact archive selection')
  paths=[PurePosixPath(p)for p in selected]
  need(all(not p.is_relative_to(q)and not q.is_relative_to(p)for i,p in enumerate(paths)for q in paths[i+1:]),'no nested duplicate archive paths')
  need('runner-temp/combined-ci/stage-processes'in selected,'outer process original streams captured')
 need('uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803'in wf
      and wf.count('uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02')==4,'frozen checkout and bounded upload-only retries')
 need("steps.private_install.outcome == 'success'"in wf and"steps.pair.outcome == 'success'"in wf,'official eligible independently from pair')
 need('python3.12 -I -S -B'in wf and'private-reference/bin/python3.12" -I -B'in wf,'system/private interpreter boundary')
 need(wf.index('--output "$RUNNER_TEMP/typed-saved-adleaf60001-native20-ci/sources-before.json"')<
      wf.index('--output "$RUNNER_TEMP/typed-saved-adleaf60001-native20-ci/source"'),'source census runs before formal stage')
 need('a.output.parent.mkdir(parents=True,exist_ok=True)'in files[base+'/verify_sources.py'],'real parent creation before strict source output')
 # Existing reports establish interfaces only and never activate this new UNBOUND stage.
 diag=json.loads(regular(root/'actual-native20-reference20-readonly-v1/report.json'))
 pure=json.loads(regular(root/'actual-native20-reference20-readonly-v1/native-proof.json'))
 native=json.loads(regular(root/'original-native20/native/report.json'))
 imain=next(n for n in ast.parse(files[base+'/integrated.py']).body if isinstance(n,ast.FunctionDef)and n.name=='main');literal={}
 for n in imain.body:
  if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ('expected','expected_gradients'):
   need(isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='dict','literal complete expected census')
   literal[n.targets[0].id]={kw.arg:ast.literal_eval(kw.value)for kw in n.value.keywords}
 need(diag['counts']==literal['expected']and diag['gradient_counts']==literal['expected_gradients']and diag['difference_count']==0,'whole actual independently read record report interfaces')
 need(native['status']=='PASS_NATIVE_ADLEAF_OWNER_ONLY'and native['completed_cases']==20
      and pure['status']=='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY'and pure['counts']['controls']==620,'actual native/pure schema')
 need(len(diag['original_weak_liveness_observations'])==20 and all(r['final_storage_expired']is True
  and all(v is False for v in r['final_tensor_weak_liveness'].values())and all(v is False for v in r['final_holder_weak_liveness'].values())
  for r in diag['original_weak_liveness_observations']),'whole actual final reference liveness fields')
 result=dict(schema='scope.saved-adleaf60001.same-run20.static-interface-check.v1',
  status='PASS_SOURCE_ONLY_COMPLETE_AVAILABLE_INPUTS_AND_ACTUAL_UNBOUND_DERIVATION',
  production_files={n:pin(s)for n,s in files.items()},parent_modules_and_workflow=11,
  original_pair_helpers=helpers,original_native_sources=24,original_official_sources=9,derived_sources=stagepins,
  unbound_rejections=rejects,native_changed=native_changed,all_original20_numeric_Owner_and620_controls_unchanged=True,
  all_pure_and_comparison_functions_unchanged=True,available_input_count=len(current),
  available_input_bytes=sum(v['bytes']for v in current.values()),available_inputs=current,
  unread_local_original_binary_archive=missing,complete79_local_census_claimed=False,actual_python_AST_modules=len(py),
  AST_module_paths=py,JSON_sources=len(jsons),workflow_shells=syntax,exact_trigger_paths=triggers,
  archive_full=len(sel['full']),archive_compact=len(sel['compact']),
  existing_report_schema_only=dict(counts=literal['expected'],gradient_counts=literal['expected_gradients'],no_credit_transferred=True),
  actual_SOURCE=None,actual_cold_pair=None,actual_ELF=None,actual_native20=None,actual_official20=None,
  actual_integrated_comparison=None,native_executed=False,Torch_executed=False,compiler_executed=False,
  source_gate_not_relaxed_for_missing_original_archive=True)
 (out/'result.json').write_text(jt(result))
 print(json.dumps(dict(status=result['status'],result=pin(jt(result)),production=11,derived=31,source_AST=len(py),
  shells=len(shells),unbound_rejections=2,available=78,external_binary_unread=1),sort_keys=True))
if __name__=='__main__':main()
,wf[:wf.index('\npermissions:')],re.M)
 need(triggers==sorted(set(lock['files'])|{base+'/source-lock.json',workflow})==sel['trigger_paths']and len(triggers)==81,'exact81 source/self trigger')
 need('branches: [codex/hia-native-20261210-closure]'in wf and'cancel-in-progress: false'in wf,'fixed actual branch and no cancellation')
 calls=set(re.findall(r'\$RUNNER_TEMP/typed-saved-adleaf60001-native20-ci/derived/([^"\s]+\.py)',wf))
 need(calls=={'native/run-native-supervised.py','pure/replay.py','comparison/compare_saved_adleaf20.py'}and calls<=set(derived),'every actual derived script path exists')
 shells=scripts(wf);syntax=[]
 for i,script in enumerate(shells):
  p=out/('step-'+format(i+1,'02d')+'.sh');p.write_text(script)
  run=subprocess.run(['bash','-n',str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
  rec=dict(index=i+1,source=pin(script),argv=['bash','-n',str(p)],returncode=run.returncode,stdout=run.stdout.decode(),stderr=run.stderr.decode());syntax.append(rec)
  need(run.returncode==0,('actual entire shell syntax',rec))
  if 'tools/archive_evidence.py'in script:need('--path 'not in script and'--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"'in script,'real archive CLI')
 archive_scripts=[s for s in shells if 'tools/archive_evidence.py'in s];need(len(archive_scripts)==2,'both full and compact original evidence')
 for script,key in zip(archive_scripts,('full','compact')):
  selected=re.findall(r'--include "([^"]+)"',script)
  need(selected==sel[key]and len(selected)==len(set(selected)),'complete exact archive selection')
  paths=[PurePosixPath(p)for p in selected]
  need(all(not p.is_relative_to(q)and not q.is_relative_to(p)for i,p in enumerate(paths)for q in paths[i+1:]),'no nested duplicate archive paths')
  need('runner-temp/combined-ci/stage-processes'in selected,'outer process original streams captured')
 need('uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803'in wf
      and wf.count('uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02')==4,'frozen checkout and bounded upload-only retries')
 need("steps.private_install.outcome == 'success'"in wf and"steps.pair.outcome == 'success'"in wf,'official eligible independently from pair')
 need('python3.12 -I -S -B'in wf and'private-reference/bin/python3.12" -I -B'in wf,'system/private interpreter boundary')
 need(wf.index('--output "$RUNNER_TEMP/typed-saved-adleaf60001-native20-ci/sources-before.json"')<
      wf.index('--output "$RUNNER_TEMP/typed-saved-adleaf60001-native20-ci/source"'),'source census runs before formal stage')
 need('a.output.parent.mkdir(parents=True,exist_ok=True)'in files[base+'/verify_sources.py'],'real parent creation before strict source output')
 # Existing reports establish interfaces only and never activate this new UNBOUND stage.
 diag=json.loads(regular(root/'actual-native20-reference20-readonly-v1/report.json'))
 pure=json.loads(regular(root/'actual-native20-reference20-readonly-v1/native-proof.json'))
 native=json.loads(regular(root/'original-native20/native/report.json'))
 imain=next(n for n in ast.parse(files[base+'/integrated.py']).body if isinstance(n,ast.FunctionDef)and n.name=='main');literal={}
 for n in imain.body:
  if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ('expected','expected_gradients'):
   need(isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='dict','literal complete expected census')
   literal[n.targets[0].id]={kw.arg:ast.literal_eval(kw.value)for kw in n.value.keywords}
 need(diag['counts']==literal['expected']and diag['gradient_counts']==literal['expected_gradients']and diag['difference_count']==0,'whole actual independently read record report interfaces')
 need(native['status']=='PASS_NATIVE_ADLEAF_OWNER_ONLY'and native['completed_cases']==20
      and pure['status']=='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY'and pure['counts']['controls']==620,'actual native/pure schema')
 need(len(diag['original_weak_liveness_observations'])==20 and all(r['final_storage_expired']is True
  and all(v is False for v in r['final_tensor_weak_liveness'].values())and all(v is False for v in r['final_holder_weak_liveness'].values())
  for r in diag['original_weak_liveness_observations']),'whole actual final reference liveness fields')
 result=dict(schema='scope.saved-adleaf60001.same-run20.static-interface-check.v1',
  status='PASS_SOURCE_ONLY_COMPLETE_AVAILABLE_INPUTS_AND_ACTUAL_UNBOUND_DERIVATION',
  production_files={n:pin(s)for n,s in files.items()},parent_modules_and_workflow=11,
  original_pair_helpers=helpers,original_native_sources=24,original_official_sources=9,derived_sources=stagepins,
  unbound_rejections=rejects,native_changed=native_changed,all_original20_numeric_Owner_and620_controls_unchanged=True,
  all_pure_and_comparison_functions_unchanged=True,available_input_count=len(current),
  available_input_bytes=sum(v['bytes']for v in current.values()),available_inputs=current,
  unread_local_original_binary_archive=missing,complete79_local_census_claimed=False,actual_python_AST_modules=len(py),
  AST_module_paths=py,JSON_sources=len(jsons),workflow_shells=syntax,exact_trigger_paths=triggers,
  archive_full=len(sel['full']),archive_compact=len(sel['compact']),
  existing_report_schema_only=dict(counts=literal['expected'],gradient_counts=literal['expected_gradients'],no_credit_transferred=True),
  actual_SOURCE=None,actual_cold_pair=None,actual_ELF=None,actual_native20=None,actual_official20=None,
  actual_integrated_comparison=None,native_executed=False,Torch_executed=False,compiler_executed=False,
  source_gate_not_relaxed_for_missing_original_archive=True)
 (out/'result.json').write_text(jt(result))
 print(json.dumps(dict(status=result['status'],result=pin(jt(result)),production=11,derived=31,source_AST=len(py),
  shells=len(shells),unbound_rejections=2,available=78,external_binary_unread=1),sort_keys=True))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Complete static Saved36 integration verification; never compile HIA, execute ELF, or import Torch."""
from pathlib import Path
import argparse,ast,hashlib,json,re,subprocess,sys,types
import yaml
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
  git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def source_functions(t):
 tree=ast.parse(t)
 return {n.name:ast.get_source_segment(t,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def whole_inverse(row):
 cur=row['before']
 for item in row['edits']:
  need(cur.count(item['before'])==item['count'],'exact forward multiplicity')
  cur=cur.replace(item['before'],item['after'])
 need(cur==row['after'],'whole forward module')
 for item in reversed(row['edits']):
  need(cur.count(item['after'])==item['count'],'exact inverse multiplicity')
  cur=cur.replace(item['after'],item['before'])
 need(cur==row['before'],'whole backward module')
 need(pin(row['before'])==row['before_pin']and pin(row['after'])==row['after_pin'],'both complete module identities')
def main():
 ap=argparse.ArgumentParser()
 for key in ('package','repository','output'):ap.add_argument('--'+key,type=Path,required=True)
 a=ap.parse_args();p=a.package.resolve(strict=True);repo=a.repository.resolve(strict=True)
 x=json.loads((p/'frozen-inputs.json').read_bytes());proof=json.loads((p/'complete-generated.json').read_bytes())
 P='tools/ci/typed_saved2090_native_v1';F='tools/ci/typed_saved2090_cold_v1';Q='tools/ci/typed_saved219_reference_v1'
 W='.github/workflows/typed-saved2090-native36.yml'
 files={n:(p/'generated'/n).read_text()for n in proof['files']}
 need(len(files)==proof['files_count']==11,'all eleven new execution leaves')
 for n,t in files.items():need(pin(t)==proof['files'][n]and(repo/n).read_text()==t,('whole new endpoint',n))
 lock=json.loads(files[P+'/source-lock.json'])
 need(pin(files[P+'/source-lock.json'])==proof['source_lock'],'whole source lock')
 need(lock['files_count']==len(lock['files'])==proof['source_inputs']==57,'complete 57 original and new runtime source inputs')
 need(P+'/source-lock.json'not in lock['files']and W not in lock['files'],'external lock identity, no digest cycle')
 need(lock['files']==proof['complete_static_input_pins'],'entire frozen source union')
 total=0;python_count=0
 for name,want in lock['files'].items():
  raw=(repo/name).read_bytes();need(pin(raw)==want,('whole finite source dependency',name));total+=len(raw)
  if name.endswith('.py'):compile(raw,name,'exec',dont_inherit=True,optimize=0);python_count+=1
  elif name.endswith('.json'):json.loads(raw)
 need(python_count==28,'all frozen Python syntax checked')
 for name,t in x['formal'].items():
  if name in lock['files']:need((repo/name).read_text()==t,('entire original formal source',name))
 for table in ('reference_files','reference_dependencies'):
  for name,item in x[table].items():
   need((repo/name).read_text()==item['text']and pin(item['text'])==item['pin'],('whole official source/dependency',name))
 pair_inv=proof['whole_formal_pair_inverse'];need(len(pair_inv)==1,'one entire pair adapter inverse')
 whole_inverse(pair_inv[0])
 need(pair_inv[0]['before']==x['formal'][F+'/pair.py']and pair_inv[0]['after']==files[P+'/formal_rebind.py'],'actual original formal pair as full parent')
 bf=source_functions(pair_inv[0]['before']);af=source_functions(pair_inv[0]['after'])
 unchanged=[n for n in bf if n!='main'];need(len(unchanged)==9 and all(bf[n]==af[n]for n in unchanged),'all nine original formal pair helpers unchanged')
 need(set(af)==set(unchanged)|{'inspect'},'one read-only main interface, no new hidden helper')
 inv=json.loads(files[P+'/whole-inverse.json'])
 need(inv['complete_formal_pair_derivation']==pair_inv and all(v is None for v in inv['actual'].values()),'all future actuals remain unknown')
 cfg=json.loads(files[P+'/derivation-config.json']);records=json.loads(files[P+'/original-record-sources.json'])
 need(records['native_files']==x['native_parent']and records['pure_replay']==x['pure_parent']and records['comparison']==x['compare_parent'],'complete original14, pure and comparator preserved')
 d=module(repo/(P+'/derive.py'),'saved2090_static_actual_generator')
 actual_cfg,parents,bodies,input_rows=d.inputs()
 need(actual_cfg==cfg and parents==records,'full actual generator input reads')
 binding=dict(schema='heptatorch.saved2090.original36.execution-binding.v1',state='UNBOUND_SOURCE_ONLY_STATIC_PREVIEW',actual_elf=None,complete_receipts={},full_native_reference_comparison=None)
 stage,edits=d.transform(parents,bodies,binding)
 need(len(stage)==21 and len(edits)==3,'all21 stage sources and all3 module inverses')
 for row in edits:whole_inverse(row)
 original=x['native_parent'];manifest=json.loads(stage['native/source-manifest.json'])
 need(len(manifest['files'])==16,'all17 admitted native-stage files')
 for n,t in stage.items():
  if n.startswith('native/')and n!='native/source-manifest.json':
   need(manifest['files'][n[7:]]==pin(t),'full native-stage manifest')
 for n,t in original.items():
  if n not in ('native/qualify.py','source-manifest.json'):need(stage['native/'+n]==t,('complete original native source unchanged',n))
 for n in ('native/saved_core.py','native/support/native.py','native/support/observer.py','native/support/arena.py','native/support/wire/protocol.py','native/support/wire/owner_client.py'):
  need(stage['native/'+n]==original[n],('all exact lifecycle/observer/protocol/Owner code',n))
 for label in ('pure/replay.py','comparison/compare_saved36.py'):
  row=next(v for v in edits if v['path']==label)
  need(source_functions(row['before'])==source_functions(row['after']),('all original reader/comparison functions exact',label))
 q=next(v for v in edits if v['path']=='native/native/qualify.py')
 oldq=source_functions(q['before']);newq=source_functions(q['after'])
 need(set(oldq)==set(newq)and all(oldq[n]==newq[n]for n in oldq if n!='bind'),'all original capture functions except complete admission unchanged')
 need(stage['native/fixed-inputs.json']==original['fixed-inputs.json']==x['reference_files'][Q+'/reference/fixed-inputs.json']['text'],'native/reference exact same36 original plan')
 plan=json.loads(original['fixed-inputs.json']);need(plan['case_count']==len(plan['cases'])==36,'original36 population')
 need(cfg['separate_controls19_in_denominator']is False,'extra19 remain a separate evidence boundary')
 preview=dict(files=stage,whole_inverses=edits,binding=binding)
 w=proof['whole_workflow_derivation'];workflow=files[W]
 need(w['before_formal']==x['formal']['.github/workflows/typed-saved2090-source-cold.yml']
      and w['before_reference']==x['reference_files']['.github/workflows/typed-saved219-reference.yml']['text']
      and w['after']==workflow,'both entire workflow parents and whole successor')
 pieces=w['selected_original_blocks'];need(len(pieces)==3,'all formal/official complete inherited stage blocks')
 for part in pieces:
  need(part['after'].replace(part['new_root'],part['old_root'])==part['before'],'whole inherited workflow block inverse')
  parent=w['before_formal']if part['role'].startswith('all four')else w['before_reference']
  need(parent.count(part['before'])==1 and workflow.count(part['after'])==1,'one whole original execution block')
 need(workflow==w['new_header']+''.join(part['after']for part in pieces)+w['new_native_stages']+w['new_archives']+w['original_uploads_after'],'entire workflow component assembly')
 u=w['original_upload_full_inverse'];up=w['original_uploads_after']
 up=up.replace(u['new_compact_scope'],u['old_compact_scope']).replace(u['new_scope'],u['old_scope'])
 up=up.replace('Typed Saved2090 original36 integrated evidence:','Typed Saved219 reference-only evidence:').replace('Typed Saved2090 original36 compact records:','Typed Saved219 compact reference records:')
 up=up.replace(u['new_prefix'],u['old_prefix'])
 need(up==w['original_uploads_before']and up in w['before_reference'],'entire original artifact receipt/retry blocks inverse')
 tree=yaml.load(workflow,Loader=yaml.BaseLoader)
 need(set(tree['on'])=={'push'}and tree['on']['push']['branches']==['codex/hia-native-20261210-closure'],'only ordinary branch push')
 need(tree['permissions']=={'contents':'read'}and tree['concurrency']['cancel-in-progress']=='false','readonly API permission/no in-progress cancel')
 wanted_paths=sorted(set(lock['files'])|{P+'/source-lock.json',W})
 need(tree['on']['push']['paths']==wanted_paths==w['finite_input_paths'],'all59 finite exact triggers; no wildcards')
 job=tree['jobs']['complete-original36']
 need(job['runs-on']=='ubuntu-24.04'and job['timeout-minutes']=='180'
  and job['defaults']['run']['shell']=='python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}','exact runner/capture defaults')
 steps=job['steps'];ids=[v['id']for v in steps if'id'in v];need(len(ids)==len(set(ids)),'unique stage identifiers')
 need({'derivation','native36','pure36','compare36','original_reference'}<=set(ids),'all independent actual stage boundaries')
 need(sum('SOURCE'in s.get('name','')and '--source-sha256'in s.get('run','')for s in steps)==1,'one formal SOURCE')
 need(sum(s.get('run','').startswith('python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/typed_saved2090_cold_v1/build.py"')for s in steps)==2,'two independent original full cold builds')
 need(sum(s.get('run','').startswith('python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/typed_saved2090_cold_v1/pair.py"')for s in steps)==1,'one full original120 pair')
 need(sum(s.get('run','').startswith('python3.12 -I -S -B tools/ci/typed_saved219_reference_v1/reference/collect.py')for s in steps)==1,'one unchanged original four-process official36')
 bash_count=0
 for step in steps:
  if 'run'in step:
   script=re.sub(r'\$\{\{.*?\}\}','STATIC_EXPRESSION',step['run'])
   check=subprocess.run(['bash','-n'],input=script.encode(),capture_output=True,check=False)
   need(check.returncode==0,('complete shell syntax',step['name'],check.stderr.decode()));bash_count+=1
 need(len([s for s in steps if s.get('uses','').startswith('actions/upload-artifact@')])==4,'full/compact original bounded retry')
 for key in ('full','compact'):
  paths=w['archive_paths'][key];need(len(paths)==len(set(paths)),('no duplicate archive input',key))
  need('$RUNNER_TEMP/combined-ci/stage-processes'in paths,'all actual supervised records archived')
  if key=='compact':
   need('$RUNNER_TEMP/typed-saved2090-native36-ci/saved-reference'in paths
        and '$RUNNER_TEMP/typed-saved2090-native36-ci/native36'in paths
        and '$RUNNER_TEMP/typed-saved2090-native36-ci/derived'in paths,'complete original23/native raw/staged source in compact')
   need(not any('/private-reference'in x or '/installed-reference'in x or '/wheels'in x for x in paths),'installed bodies remain full primary only')
 # Unbound preview must reject before opening a build or launching a process.
 bridge=module(repo/(P+'/admission.py'),'saved2090_unbound_admission_rejection')
 fixture=a.output.parent/'unbound-source-only-binding.json';need(not fixture.exists(),'fresh static unbound fixture')
 fixture.write_text(json.dumps(binding,sort_keys=True,indent=2)+'\n')
 try:bridge.bind('/nonexistent/never-product-executed',fixture)
 except AssertionError as error:
  need(str(error)=='only actual same-run SOURCE/cold can activate the native capture','unbound rejection occurs before any build access')
  rejection=dict(type=type(error).__name__,message=str(error))
 else:raise AssertionError('unbound stage accepted')
 result=dict(schema='heptatorch.saved2090.original36.complete-static-review.v1',
  status='PASS_COMPLETE_SOURCE_DERIVATION_BINDING_AND_WORKFLOW_SYNTAX_ONLY',
  production_files=proof['files'],source_lock=proof['source_lock'],source_inputs=57,
  source_input_bytes=total,all57_complete_identities=True,python_AST_modules=python_count,
  exact_formal_pair_helpers=unchanged,formal_pair_edits=len(pair_inv[0]['edits']),
  runtime_module_inverses=[dict(path=v['path'],before_pin=v['before_pin'],after_pin=v['after_pin'],edits=len(v['edits']))for v in edits],
  unbound_derived_sources={k:pin(v)for k,v in sorted(stage.items())},unbound_execution_rejection=rejection,
  all_original36_recipe_bytes=True,all_original_saved_core_owner_observer_support_bytes=True,
  original_pure_and_comparison_functions_unchanged=True,workflow_pin=pin(workflow),
  workflow_steps=len(steps),whole_run_shell_syntax_checks=bash_count,
  complete_original_installation_and_four_process_collect_inverse=True,
  formal_helper_and_resource_body_unchanged=True,native36_frames_planned=1332,
  native36_owner_records_planned=4032,strict_snapshots_planned=756,fields_planned=12852,
  directed_relationships_planned=396,relationship_fields_planned=1584,saved_events_planned=288,
  actual_SOURCE=None,actual_cold=None,actual_ELF=None,actual_native=None,actual_Torch=None,actual_comparison=None,
  no_predicted_result_written_into_runtime_binding=True,separate19_controls_not_counted=True)
 need(not a.output.exists(),'fresh static result')
 a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 (a.output.parent/'unbound-derived-complete.json').write_text(json.dumps(preview,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status=result['status'],production_files=11,source_inputs=57,Python_AST=python_count,
  derived_files=21,workflow_steps=len(steps),shell_syntax=bash_count,result=pin(a.output.read_bytes()),
  native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()



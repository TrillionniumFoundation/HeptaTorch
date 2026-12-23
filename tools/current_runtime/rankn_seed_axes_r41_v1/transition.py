#!/usr/bin/env python3
"""Versioned domain transition: retain the original six results and verify two actual-Torch admissions."""
import argparse,hashlib,importlib,json,os,stat,subprocess,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('repository','client','binary','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--expected-image-sha256',required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,'unoptimized -I -S -B')
 need(all(x.is_absolute()for x in(a.repository,a.client,a.binary,a.output))and not a.output.exists(),'fresh absolute output')
 watch={}
 def read(path,expected=None):
  st=path.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(path,*path.parents)),'direct complete input')
  raw=path.read_bytes();meta={**pin(raw),'physical':{k:str(getattr(st,k))for k in FIELDS}}
  need(meta['physical']=={k:str(getattr(path.lstat(),k))for k in FIELDS},'stable read')
  if expected:need(pin(raw)==expected,'fixed input pin')
  if str(path)in watch:need(watch[str(path)]==meta,'input unchanged')
  watch[str(path)]=meta;return raw
 P=Path(__file__).absolute().parent;read(Path(__file__).absolute())
 dpath=P/'transition_inputs.py';draw=read(dpath);D=types.ModuleType('exact_original_inputs');D.__file__=str(dpath);exec(compile(draw,str(dpath),'exec'),D.__dict__)
 cases,pins=D.load(a.repository)
 for name,expected in pins.items():read(Path(name),expected)
 rm=json.loads(read(P/'TRANSITION_REFERENCE.json'));reference=json.loads(read(P/'transition-reference.json',rm['reference']))
 read(P/'transition-torch-report.json',rm['capture_report']);read(P/'transition_torch.py',rm['capture_driver'])
 need([x['case']for x in reference['cases']]==cases and len(cases)==2 and reference['native_results_used']is False,'original exact two cases with independent actual reference')
 helper_path=a.repository/'tools/current_runtime/rankn_f64_regression_r41_v1/reduce.py';helper=read(helper_path,{'bytes':16631,'sha256':'ed51aabf18ba2d40a8c0e25f2f4067b959f4792a5802aba218e29b6ed0e9f200'})
 M=types.ModuleType('unchanged_lifetime_observer');M.__file__=str(helper_path);exec(compile(helper,str(helper_path),'exec'),M.__dict__)
 image=pin(read(a.binary));need(image['sha256']==a.expected_image_sha256,'exact selected image')
 client={p.name:pin(read(p))for p in sorted((a.client/'heptatorch').glob('*.py'))};need(len(client)==13 and {p.name for p in(a.client/'heptatorch').iterdir()}==set(client),'complete original thirteen-module client')
 a.output.mkdir(parents=True,exist_ok=False);M.save(a.output/'request.json',{'argv':sys.argv,'image':image,'client':client,'reference':rm,'inputs_before':watch.copy()})
 old_path=a.repository/'tools/current_runtime/rankn_f64_regression_r41_v1/seed_controls.py';old_out=a.output/'original-seed6'
 command=[sys.executable,'-I','-S','-B',str(old_path),'--client',str(a.client),'--binary',str(a.binary),'--expected-image-sha256',a.expected_image_sha256,'--output',str(old_out)]
 with(a.output/'original-seed6.stdout.bin').open('xb')as so,(a.output/'original-seed6.stderr.bin').open('xb')as se:completed=subprocess.run(command,stdout=so,stderr=se,timeout=240,check=False)
 oldraw=read(old_out/'report.json');old=json.loads(oldraw)
 legacy_run={'argv':command,'exit_code':completed.returncode,'report':pin(oldraw),'stdout':pin((a.output/'original-seed6.stdout.bin').read_bytes()),'stderr':pin((a.output/'original-seed6.stderr.bin').read_bytes()),'original_driver_unmodified':True}
 M.save(a.output/'original-seed6.terminal.json',legacy_run)
 changed={c['id']for c in cases};expected_ids={'external-seed-rank'+str(rank)+'-'+kind for rank in(5,64)for kind in('nonfinite_storage_gaps','logical_nonfinite','noncontiguous_three_axes')}
 need(completed.returncode==2 and old['status']=='FAILURES_PRESERVED'and old['cases']==6 and old['passed']==4 and old['failed']==2 and old['complete_population']is True,'original suite remains an explicit four-pass/two-domain-change result')
 need(old['image']==image and old['runner']==D.PINS['seed_controls.py']and old['unchanged_regression_helper']==D.PINS['run.py'],'same image and complete original sources')
 need({r['id']for r in old['results']}==expected_ids,'exact complete old population')
 for row in old['results']:
  need(row['lifetime']['status']=='PASS'and row['lifetime']['all_public_handles_revoked']is True and row['lifetime']['errors']==[]and row['wire_replay']is True,'all original lifecycle and replay results preserved')
  if row['id']in changed:
   error=row['error'];need(row['status']=='FAIL'and error['type']=='AssertionError'and error['native_status']is None and error['message']=='unsupported external seed: operation unexpectedly succeeded','only exact old domain refusal changes')
  else:need(row['status']=='PASS'and row['error']is None,'every original safety case still passes unchanged')
 sys.path.insert(0,str(a.client));api=importlib.import_module('heptatorch');by_id={r['id']:r for r in reference['cases']}
 def observe(session,api,case,rank,observation):
  expected=by_id[case['id']];base,view=M.create(session,api,case['original_case']['right'],rank,True);view.retain_grad()
  first=session.from_bytes(bytes.fromhex(case['first_hex']),case['first_shape'],dtype=api.float64)
  view.backward(first,retain_graph=True);leaf,retained=base.grad,view.grad
  M.compare(observation,'initial.leaf',leaf,expected['initial']['right_base'],rank,True);M.compare(observation,'initial.retained',retained,expected['initial']['right'],rank,True)
  held=[(retained,M.snapshot(retained))];seed_base,seed=M.create(session,api,case['original_case']['seed'],rank,False)
  need(seed_base.to_bytes().hex()==case['original_case']['seed']['data_hex'],'exact original seed storage including unused NaNs')
  handle=seed_base._handle;seed_base.release()
  try:session.native.command(96,handle,4)
  except api.NativeError as error:need(error.status==1,'seed parent public handle revoked')
  else:raise AssertionError('seed parent handle survived release')
  M.compare(observation,'seed.logical',seed,expected['seed'],rank)
  before={name:M.snapshot(t)for name,t in [('base',base),('view',view),('seed',seed),('first',first)]};observation['completed_backward_rounds']=1
  for index,incoming in enumerate((seed,first)):
   view.backward(incoming,retain_graph=index==0)
   need(base.grad is leaf and view.grad is not held[-1][0],'stable leaf and fresh retained identity')
   M.compare(observation,'backward/'+str(index)+'/leaf',base.grad,expected['events'][index]['right_base'],rank,True)
   M.compare(observation,'backward/'+str(index)+'/retained',view.grad,expected['events'][index]['right'],rank,True)
   for obj,prior in held:need(M.snapshot(obj)==prior,'held original retained aliases unchanged')
   held.append((view.grad,M.snapshot(view.grad)))
   need({name:M.snapshot(t)for name,t in [('base',base),('view',view),('seed',seed),('first',first)]}==before,'forward and seed bytes, metadata and Versions unchanged')
   need(session.audit(),'audit after accepted high-axis seed and original ones retry');observation['completed_backward_rounds']+=1
  observation['seed_parent_released']=True;observation['unused_nan_storage_preserved']=True
 M.observe=observe;rows=[]
 for case in cases:
  row=M.execute_case(api,a.binary,a.expected_image_sha256,a.output/'positive-torch2'/case['id'],case,case['rank']);row['reference_id']=case['id'];rows.append(row)
  print(json.dumps({'id':case['id'],'status':row['status'],'lifetime':row['lifetime']['status'],'wire_replay':row['wire_replay']}),flush=True)
 for path,meta in list(watch.items()):read(Path(path),{k:meta[k]for k in('bytes','sha256')})
 passed=sum(r['status']=='PASS'for r in rows)
 report={'schema':'heptatorch.rankn-seed-axes.domain-transition.r41.v1','status':'PASS_DOMAIN_TRANSITION'if passed==2 else'FAILURES_PRESERVED','image':image,'legacy_suite_status_retained':old['status'],'legacy_semantic_passed':4,'legacy_changed_domain_cases':sorted(changed),'legacy_unchanged_safety_cases_passed':4,'legacy_lifetime_passed':6,'legacy_wire_replay_passed':6,'original_driver_expectations_changed':False,'legacy_run':legacy_run,'positive_actual_torch_cases':2,'positive_passed':passed,'positive_lifetime_passed':sum(r['lifetime']['status']=='PASS'for r in rows),'positive_wire_replay_passed':sum(r['wire_replay']for r in rows),'reference':rm,'all_input_bytes_and_nine_fields_unchanged':True,'inputs_after':watch,'torch_executed':False,'results':[{'id':r['reference_id'],'status':r['status'],'error':r.get('error'),'lifetime':r['lifetime'],'wire_replay':r['wire_replay'],'failed_comparisons':[x['label']for x in r['observation']['comparisons']if not x['passed']]}for r in rows]}
 M.save(a.output/'report.json',report);print(json.dumps({'status':report['status'],'positive_passed':passed,'legacy_status':old['status'],'report':pin((a.output/'report.json').read_bytes())}),flush=True);return 0 if passed==2 else 2
if __name__=='__main__':raise SystemExit(main())

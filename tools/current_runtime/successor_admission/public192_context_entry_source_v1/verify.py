"""Verify the exact source-only public192 context fix and frozen controls."""
import argparse,hashlib,importlib.util,json,pathlib,shutil,stat,subprocess,sys
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def load_json(p):return json.loads(p.read_bytes())
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def identity(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def semantic(report):
 rows=[]
 for r in report['results']:
  s=r['stage'];rows.append({'version':r['version'],'case':r['case'],'events':r['events'],'status':s['status'],'result_type':s.get('result_type'),'return_value_serialized':s.get('return_value_serialized'),'error_last_line':s.get('traceback','').strip().splitlines()[-1] if s.get('traceback') else None,'interpreter_state_restored':r['interpreter_state_restored'],'legacy_stage_status_is_not_admission':r['legacy_stage_status_is_not_admission']})
 return {'status':report['status'],'executed_callbacks':report['executed_callbacks'],'cases':report['cases'],'results':rows,'original_stage_unchanged':report['original_stage_unchanged'],'original_numeric_assertions_unchanged':report['original_numeric_assertions_unchanged'],'source33_qualified':report['source33_qualified'],'original35_qualified':report['original35_qualified'],'native_executed':report['native_executed'],'Torch_executed':report['Torch_executed']}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=pathlib.Path);ap.add_argument('--replay-controls',action='store_true');a=ap.parse_args();root=pathlib.Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);manifest=load_json(root/'publication-manifest.json');before={}
 for row in manifest['members']:
  rel=pathlib.PurePosixPath(row['path']);need(not rel.is_absolute() and '..' not in rel.parts and str(rel)==row['path'],'safe relative member')
  p=root.joinpath(*rel.parts);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'one regular input')
  raw=p.read_bytes();need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'whole public member');before[row['path']]=identity(p)
 spec=importlib.util.spec_from_file_location('public192_context_applier',root/'source/apply.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 old=(root/'source/before.py').read_bytes();new=(root/'source/after.py').read_bytes();need(module.apply(old)==new and module.inverse(new)==old,'whole forward/inverse')
 replay=None
 if a.replay_controls:
  work=out/'controls';(work/'source').mkdir(parents=True)
  for name in ('before.py','after.py','controls.py'):(work/'source'/name).write_bytes((root/'source'/name).read_bytes())
  p=subprocess.run([sys.executable,'-I','-S','-B',str(work/'source/controls.py')],capture_output=True,timeout=1200)
  (out/'control.stdout').write_bytes(p.stdout);(out/'control.stderr').write_bytes(p.stderr);need(p.returncode==0 and p.stderr==b'','complete control process')
  original=semantic(load_json(root/'evidence/controls-report.json'));fresh=semantic(load_json(work/'controls-v1/report.json'));need(original==fresh,'all stated control semantics')
  save(out/'original-semantics.json',original);save(out/'fresh-semantics.json',fresh);replay={'exit_code':0,'all16_semantics_equal':True,'raw_paths_and_elapsed_times_not_claimed_equal':True}
 for row in manifest['members']:
  p=root/row['path'];need(identity(p)==before[row['path']] and sha(p.read_bytes())==row['sha256'],'public inputs stable')
 report={'status':'PASS_EXACT_PUBLIC192_CONTEXT_SOURCE_INCREMENT','members':len(before),'whole_source_inverse':True,'control_replay':replay,'original_actual_status':'BLOCKED_REAL_PUBLIC192_SOURCE_CONTEXT','observed_input_payloads_in_this_packet':False,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False}
 save(out/'report.json',report);save(out/'public-input-physical-identities.json',before);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

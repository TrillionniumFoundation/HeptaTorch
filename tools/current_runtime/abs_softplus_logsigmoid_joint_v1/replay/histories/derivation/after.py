"""Recheck complete saved activation histories and session-mode controls."""
import argparse,copy,hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v,sort=True):return(json.dumps(v,sort_keys=sort,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def safe(s):
 p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute()and '\\'not in s and all(x not in('.','..')for x in p.parts)
 return s
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restored',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--runs',type=Path,required=True);ap.add_argument('--offline',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 root=a.restored.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 manifest=json.loads(a.manifest.read_bytes());spec=json.loads(a.runs.read_bytes())
 assert manifest['schema']in('heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1','heptatorch.abs-softplus-logsigmoid-joint.scientific-records.v1')
 assert spec['schema']=='heptatorch.abs-softplus-logsigmoid-joint.frozen-history-replay-plan.v1'
 rows=manifest['files'];by_source={r['source']:r for r in rows};assert len(by_source)==len(rows)
 observed={};terminals=[];results=[];control_results=[]
 def mapped(source):
  row=by_source[source];p=root/safe(row['path']);assert p.resolve(strict=True)==p
  ph=physical(p);b=p.read_bytes();assert physical(p)==ph
  assert pin(b)=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(int(ph['st_mode']))==row['mode']
  now={'physical':ph,**pin(b)}
  assert str(p)not in observed or observed[str(p)]==now
  observed[str(p)]=now;return p
 def directory(source):
  prefix=source.rstrip('/')+'/';members=[(s,r)for s,r in by_source.items()if s.startswith(prefix)]
  assert members,('source directory closure absent',source)
  candidates=set()
  for original,row in members:
   target=root/safe(row['path']);relative=PurePosixPath(original[len(prefix):])
   parent=target
   for _ in relative.parts:parent=parent.parent
   assert parent.joinpath(*relative.parts)==target
   candidates.add(parent)
  assert len(candidates)==1,('directory aliases are not contiguous',source,sorted(map(str,candidates)))
  result=candidates.pop();assert result.is_dir()and not result.is_symlink();return result
 def load(path):return json.loads(path.read_bytes())
 def execute(name,script,args,expected):
  control=out/'controls'/name;control.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,'-I','-S','-B',str(a.offline.resolve(strict=True)),'--sha256',pin(script.read_bytes())['sha256'],str(script),*map(str,args)]
  save(control/'request.json',{'argv':argv,'cwd':str(out),'timeout_seconds':180,'stdin_bytes':0,'new_native_Torch_compiler_allowed':False,'expected_exit_code':expected})
  t=time.monotonic();proc=subprocess.Popen(argv,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  save(control/'started.json',{'pid':proc.pid,'started_ns':time.time_ns()});timeout=False
  try:stdout,stderr=proc.communicate(timeout=180)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(proc.pid,signal.SIGTERM)
   try:stdout,stderr=proc.communicate(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate()
  save(control/'stdout.bin',stdout);save(control/'stderr.bin',stderr)
  term={'name':name,'exit_code':proc.returncode,'expected_exit_code':expected,'timed_out':timeout,'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'stdout':pin(stdout),'stderr':pin(stderr),'seconds':time.monotonic()-t}
  save(control/'terminal.json',term);terminals.append(term);print(json.dumps(term,sort_keys=True),flush=True)
  assert proc.returncode==expected and not timeout and not stderr,(name,term)
 def relocate_profile(name,source):
  old_path=mapped(source);old_bytes=old_path.read_bytes();before=json.loads(old_bytes);after=copy.deepcopy(before)
  styles=[v for v in(False,True)if enc(before,v)==old_bytes];assert styles,('profile serialization not reversible',source)
  style=styles[-1];after['bindings']=str(directory(before['bindings']))
  if isinstance(before['modules'],dict):modules=before['modules']
  else:modules={r['name']:{k:r[k]for k in('bytes','sha256')}for r in before['modules']}
  assert len(modules)==12
  bindings=Path(after['bindings']);assert {p.name for p in bindings.glob('*.py')}==set(modules)
  for filename,expected in modules.items():
   p=mapped(before['bindings'].rstrip('/')+'/'+filename)
   assert p==bindings/filename and pin(p.read_bytes())==expected
  changed=[]
  if 'products'in before:
   for key,value in before['products'].items():
    p=mapped(value['path']);assert pin(p.read_bytes())=={k:value[k]for k in('bytes','sha256')}
    after['products'][key]['path']=str(p);changed.append(('products',key,value['path']))
  else:
   for key in('image','runtime','build'):
    value=before[key];p=mapped(value['path']);assert pin(p.read_bytes())=={k:value[k]for k in('bytes','sha256')}
    after[key]['path']=str(p);changed.append((key,None,value['path']))
  reverse=copy.deepcopy(after);reverse['bindings']=before['bindings']
  for key,sub,old in changed:
   if sub is None:reverse[key]['path']=old
   else:reverse[key][sub]['path']=old
  assert reverse==before and enc(reverse,style)==old_bytes
  path=out/'profiles'/(name+'.json');save(path,enc(after,style))
  save(out/'profile-inverses'/(name+'.json'),{'before_utf8':old_bytes.decode(),'after_utf8':path.read_text(),'source_profile':source,'whole_file_inverse':True,'only_bound_paths_changed':True,'all_product_and_module_numeric_pins_unchanged':True})
  return path
 seen_names=set()
 for item in spec['runs']:
  name=item['name'];assert safe(name)==name and '/'not in name and name not in seen_names;seen_names.add(name)
  case_count=item['cases'];passed=item['expected_passed'];assert type(case_count)is int and 0<=passed<=case_count
  profile=relocate_profile(name,item['profile']);plan=mapped(item['plan']);observer=mapped(item['observer']);runner=mapped(item['runner']);comparer=mapped(item['comparer'])
  reference=directory(item['reference']);native=directory(item['native']);saved_wire=directory(item['wire'])if item.get('wire')else None;saved_compare=directory(item['comparison'])
  captured=load(native/'report.json');frozen_wire=load(saved_wire/'report.json')if saved_wire else None;frozen_comparison=load(saved_compare/'report.json')
  assert captured['cases']==captured['sessions']==case_count and captured['native_executed']is True and captured['frames']==item['frames']
  if frozen_wire is not None:
   assert frozen_wire['cases']==frozen_wire['sessions']==case_count and frozen_wire['native_executed']is False and frozen_wire['frames']==item['frames']
  else:assert name in('f64-baseline','f64-composite')and captured['status']=='CAPTURED_NATIVE_F64_MSE93'
  assert frozen_comparison['cases']==case_count and frozen_comparison['passed']==passed
  wire=out/(name+'-wire');execute(name+'-wire',runner,['--profile',profile,'--plan',plan,'--observer',observer,'--replay',native,'--output',wire],0)
  assert(wire/'case-results.json').read_bytes()==(native/'case-results.json').read_bytes()
  actual=load(wire/'report.json')
  if saved_wire is not None:
   assert(wire/'case-results.json').read_bytes()==(saved_wire/'case-results.json').read_bytes();original=copy.deepcopy(frozen_wire)
  else:
   assert actual['status']=='PASS_COMPLETE_F64_MSE93_WIRE_REPLAY'and actual['native_executed']is False
   original=copy.deepcopy(captured);actual['status']=captured['status'];actual['native_executed']=captured['native_executed']
  for key in('elapsed_seconds',):actual.pop(key,None);original.pop(key,None)
  assert actual==original,(name,'wire report')
  compare=out/(name+'-compare');execute(name+'-compare',comparer,['--reference',reference,'--native',wire,'--plan',plan,'--output',compare],0 if passed==case_count else 1)
  assert(compare/'case-comparisons.json').read_bytes()==(saved_compare/'case-comparisons.json').read_bytes()
  assert load(compare/'report.json')==frozen_comparison
  results.append({'name':name,'cases':case_count,'sessions':case_count,'frames':item['frames'],'semantic_passed':passed,'historical_wire_record_present':saved_wire is not None,'failed_ids':frozen_comparison['failed_ids'],'same_original_observer_plan_reference_comparer':True,'all_original_comparison_differences_exactly_preserved':True,'prequalification_invalid_observer':item['prequalification_invalid_observer'],'acceptance_coverage_claimed':item['acceptance_coverage_claimed']})
 assert len(results)==len(spec['runs'])and len(results)>0
 for item in spec['controls']:
  name=item['name'];assert safe(name)==name and '/'not in name and name not in seen_names;seen_names.add(name)
  assert (item['checks'],item['sessions'],item['frames'])==(11,3,122)
  profile=relocate_profile(name,item['profile']);plan=mapped(item['plan']);runner=mapped(item['runner'])
  native=directory(item['native']);saved_wire=directory(item['wire']);captured=load(native/'report.json');original=load(saved_wire/'report.json')
  assert captured['controls']==original['controls']==11 and captured['sessions']==original['sessions']==3 and captured['frames']==original['frames']==122
  assert captured['native_executed']is True and original['native_executed']is False
  wire=out/(name+'-wire');execute(name+'-wire',runner,['--profile',profile,'--plan',plan,'--replay',native,'--output',wire],0)
  assert (wire/'control-results.json').read_bytes()==(native/'control-results.json').read_bytes()==(saved_wire/'control-results.json').read_bytes()
  actual=load(wire/'report.json');actual.pop('elapsed_seconds',None);expected=copy.deepcopy(original);expected.pop('elapsed_seconds',None);assert actual==expected
  control_results.append({'name':name,'checks':11,'sessions':3,'frames':122,'same_original_control_runner_and_plan':True,'all_original_control_results_and_complete_wire_exactly_preserved':True})
 assert len(control_results)==len(spec['controls'])==1
 for path,before in observed.items():
  p=Path(path);assert {'physical':physical(p),**pin(p.read_bytes())}==before
 save(out/'inputs-before-after.json',{'files':observed,'all_restored_input_bytes_and_physical_identities_unchanged':True})
 report={'schema':'heptatorch.abs-softplus-logsigmoid-joint.complete-history-replay-result.v1','status':'PASS_ALL_FROZEN_HISTORY_WIRE_AND_ORIGINAL_COMPARISONS','runs':results,'run_count':len(results),'replayed_cases':sum(r['cases']for r in results),'replayed_sessions':sum(r['sessions']for r in results),'replayed_frames':sum(r['frames']for r in results),'historical_failures_preserved':True,'profile_whole_byte_inverses':len(results)+len(control_results),'controls':control_results,'control_checks':sum(r['checks']for r in control_results),'control_sessions':sum(r['sessions']for r in control_results),'control_frames':sum(r['frames']for r in control_results),'invalid_observer_history_is_not_final_functional_coverage':True,'new_native_Torch_compiler_execution':False,'new_default_or_full_rewrite_qualification':False,'terminals':terminals,'seconds':time.monotonic()-started}
 save(out/'report.json',report);print(json.dumps({k:report[k]for k in('status','run_count','replayed_cases','replayed_sessions','replayed_frames','seconds')},sort_keys=True))
if __name__=='__main__':main()

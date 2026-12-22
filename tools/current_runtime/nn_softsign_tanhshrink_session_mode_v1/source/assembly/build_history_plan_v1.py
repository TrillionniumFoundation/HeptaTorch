"""Derive the complete saved activation histories from exact recorded worker requests."""
import hashlib,json,os,stat,time
from pathlib import Path
P=Path("/var/tmp/HeptaTorch-activation-mode-joint-publication-v1")
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
observed={}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 ph={k:str(getattr(s,k))for k in FIELDS};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in FIELDS}
 if expected:assert pin(b)=={k:expected[k]for k in('bytes','sha256')},str(p)
 row={'physical':ph,**pin(b)};assert str(p)not in observed or observed[str(p)]==row;observed[str(p)]=row;return b
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
specs=json.loads("[{\"bytes\":8392093,\"path\":\"/var/tmp/HeptaTorch-root-activation-scientific-handoff-v1/scientific-inputs.json\",\"sha256\":\"5ff164ab5d2fa1a27216d7317f4ac747c7802b7446fab13a5864e0cd66943594\"},{\"bytes\":1653179,\"path\":\"/var/tmp/HeptaTorch-session-mode-tanhshrink-handoff-v1/scientific-inputs.json\",\"sha256\":\"217d1623a054ef798e0fc95f0d5bdcd101100ca6a1f08731d93fc756584db2ba\"},{\"bytes\":5018790,\"path\":\"/var/tmp/HeptaTorch-tanhshrink-f32-handoff-v1/inventory.json\",\"sha256\":\"1d18b9e864e5f6f0bc5b0b3c553d7de412cc92bbd52fb567e0c356f82fb0f9f5\"},{\"bytes\":4091337,\"path\":\"/var/tmp/HeptaTorch-mode-tanh-regression471-handoff-v1/scientific-inputs.json\",\"sha256\":\"710ad63e3e4ff95e014d53c0bdb648005eba39ed8a14b528436d14d829eae0c6\"}]")
paths=set()
for spec in specs:
 v=json.loads(read(spec['path'],spec));paths.update(r.get('source',r.get('path'))for r in v['files'])
probe=json.loads(read(P/'source/history-probe-v1.json',{'bytes':59353,'sha256':'632b4ef64574ead78343310450b26480c97eeb7fd0c5cd8bfb3bee3bada579c5'}))
requests=[]
for source in sorted(paths):
 if not source.endswith('request.json'):continue
 b=read(source);v=json.loads(b)
 if isinstance(v,dict)and isinstance(v.get('argv'),list)and'--output'in v['argv']:
  argv=v['argv'];i=argv.index('--output');assert i+1<len(argv);requests.append({'path':source,'argv':argv,'output':argv[i+1]})
def original(output,replay):
 hits=[x for x in requests if x['output']==output and ('--replay'in x['argv'])==replay]
 assert hits,('original argv absent',output,replay)
 assert len({json.dumps(x['argv'])for x in hits})==1,('ambiguous original argv',output,[x['path']for x in hits])
 return hits[0],hits
def option(req,name):
 argv=req['argv'];assert argv.count(name)==1;return argv[argv.index(name)+1]
def script(req):
 argv=req['argv'];end=next((i for i,x in enumerate(argv)if x.startswith('--')),len(argv));items=[x for x in argv[:end]if x.endswith('.py')];assert len(items)==1,argv;return items[0]
names={
 '/var/tmp/HeptaTorch-root-activation-joint-v1/candidate-v1/qualifications/softsign188-v1':'softsign-final-joint',
 '/var/tmp/HeptaTorch-root-activation-joint-v1/candidate-v1/regressions/diagnostic9-v1':'layout9-final-joint',
 '/var/tmp/HeptaTorch-root-activation-joint-v1/candidate-v1/regressions/l1_410-v1':'l1-final-joint',
 '/var/tmp/HeptaTorch-root-activation-joint-v1/candidate-v1/regressions/weighted_f32_173-v1':'weighted-f32-final-joint',
 '/var/tmp/HeptaTorch-root-softsign-f32-v1/frozen-v1/baseline':'softsign-invalid-introspection-baseline-v1',
 '/var/tmp/HeptaTorch-root-softsign-f32-v2/candidate-v1-native-command':'softsign-native-command-v1',
 '/var/tmp/HeptaTorch-root-softsign-f32-v2/candidate-v2-session-mode':'softsign-session-mode-v2',
 '/var/tmp/HeptaTorch-root-softsign-f32-v2/frozen-v1/baseline':'softsign-baseline-v2',
 '/var/tmp/HeptaTorch-session-mode-tanhshrink-joint-v1/qualification-v1/parity':'mode-final-joint',
 '/var/tmp/HeptaTorch-session-mode-v1/qualification-v1/parity':'mode-standalone'}
runs=[];aliases=[]
for item in probe['runs']:
 root=item['root']
 if root not in names:
  assert root=='/var/tmp/HeptaTorch-root-activation-joint-v1/candidate-v1/qualifications/tanhshrink188-v1';continue
 capture,ca=original(root+'/native',False);replay,wa=original(root+'/wire',True);compare,qa=original(root+'/comparison',False)
 assert script(capture)==script(replay)and option(capture,'--profile')==option(replay,'--profile')
 assert option(capture,'--observer')==option(replay,'--observer')and option(capture,'--plan')==option(replay,'--plan')==option(compare,'--plan')
 assert option(replay,'--replay')==root+'/native'and option(compare,'--native')in(root+'/native',root+'/wire')
 report=json.loads(read(root+'/native/report.json'));comparison=json.loads(read(root+'/comparison/report.json'));wire=json.loads(read(root+'/wire/report.json'))
 assert report==item['native_report']and comparison==item['comparison']and report['cases']==report['sessions']==wire['cases']==wire['sessions']
 assert report['frames']==wire['frames']and report['native_executed']is True and wire['native_executed']is False
 ref=option(compare,'--reference');reference_pin=pin(read(Path(ref)/'case-results.json'))
 run={'name':names[root],'root':root,'cases':report['cases'],'sessions':report['sessions'],'frames':report['frames'],'expected_passed':comparison['passed'],'policy':comparison['policy'],
 'profile':option(capture,'--profile'),'plan':option(capture,'--plan'),'observer':option(capture,'--observer'),'runner':script(capture),'comparer':script(compare),
 'reference':ref,'native':root+'/native','wire':root+'/wire','comparison':root+'/comparison','capture_request':capture['path'],'replay_request':replay['path'],'compare_request':compare['path'],
 'reference_case_results':reference_pin,'prequalification_invalid_observer':root.startswith('/var/tmp/HeptaTorch-root-softsign-f32-v1/'),'acceptance_coverage_claimed':not root.startswith('/var/tmp/HeptaTorch-root-softsign-f32-v1/')}
 for key in('profile','plan','observer','runner','comparer'):read(run[key])
 runs.append(run);aliases.extend({'source':x['path'],'run':run['name']}for x in ca+wa+qa)
tanh_path='/var/tmp/HeptaTorch-tanhshrink-joint-publication-history-v1/successor-v2/history-plan.json'
tanh=json.loads(read(tanh_path,{'bytes':14450,'sha256':'43f64555d273144e011935945d49bc9f64eb4443beda5064fc38e8c0ee7fc0d8'}))
assert len(tanh['runs'])==6
for item in tanh['runs']:
 for key in('capture_request','replay_request','compare_request','profile','plan','observer','runner','comparer'):read(item[key])
 captured=json.loads(read(Path(item['native'])/'report.json'));comparison=json.loads(read(Path(item['comparison'])/'report.json'))
 assert captured['cases']==item['cases']and captured['frames']==item['frames']and comparison['passed']==item['expected_passed']
 runs.append({**item,'prequalification_invalid_observer':False,'acceptance_coverage_claimed':True})
assert len(runs)==16 and len({r['name']for r in runs})==16
controls=[]
for item in probe['controls']:
 root=item['root'];capture,ca=original(root+'/native',False);replay,wa=original(root+'/wire',True)
 assert script(capture)==script(replay)=='/var/tmp/HeptaTorch-session-mode-v1/frozen-v1/source/native_controls.py'
 assert option(capture,'--profile')==option(replay,'--profile')and option(capture,'--plan')==option(replay,'--plan')and option(replay,'--replay')==root+'/native'
 report=json.loads(read(root+'/native/report.json'));wire=json.loads(read(root+'/wire/report.json'))
 assert report['controls']==wire['controls']==11 and report['sessions']==wire['sessions']==3 and report['frames']==wire['frames']==122
 name='mode-final-joint-controls'if'tanhshrink'in root else'mode-standalone-controls'
 row={'name':name,'root':root,'runner':script(capture),'profile':option(capture,'--profile'),'plan':option(capture,'--plan'),'native':root+'/native','wire':root+'/wire','capture_request':capture['path'],'replay_request':replay['path'],'checks':11,'sessions':3,'frames':122}
 for key in('runner','profile','plan'):read(row[key])
 controls.append(row)
assert len(controls)==2
result={'schema':'heptatorch.activation-mode.frozen-history-replay-plan.v1','runs':runs,'controls':controls,'source_rejections':tanh['source_rejections'],'request_aliases':aliases,
 'final_combined':{'checks':1841,'numeric_or_regression_cases':1830,'native_controls':11,'sessions':1834,'frames':212479,'separate_frozen11_cases':163},
 'invalid_observer_history_is_not_final_functional_coverage':True,'runtime_or_reference_or_comparer_modified':False,'native_Torch_compiler_executed':False}
rp=save(P/'source/history-plan-v1.json',result)
for path,old in list(observed.items()):read(path);assert observed[path]==old
ip=save(P/'source/history-plan-inputs-before-after.json',{'files':observed,'all_original_full_bytes_and_physical9_unchanged':True})
report={'status':'PASS_ALL_ORIGINAL_HISTORY_REQUEST_BINDINGS','runs':len(runs),'cases':sum(r['cases']for r in runs),'sessions':sum(r['sessions']for r in runs),'frames':sum(r['frames']for r in runs),'controls_runs':len(controls),'controls':22,'control_sessions':6,'control_frames':244,'plan':rp,'inputs':ip,'input_count':len(observed),'new_native_Torch_compiler_execution':False}
save(P/'source/history-plan-report.json',report);print(json.dumps(report,sort_keys=True))

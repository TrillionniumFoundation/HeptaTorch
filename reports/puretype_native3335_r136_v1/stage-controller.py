import hashlib,importlib.util,json,sys
from pathlib import Path
q=json.load(sys.stdin)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
o=Path(q['output']);o.mkdir(parents=True,exist_ok=False);save(o/'stage-request.json',q);frozen={}
for f in q['files']:
 b=f['text'].encode();need(pin(b)==dict(bytes=f['bytes'],sha256=f['sha256']),'whole authored admission input');p=o/f['path']
 if p.suffix=='.py':compile(b,str(p),'exec')
 p.write_bytes(b);p.chmod(0o444);frozen[str(p)]=pin(b)
inv=json.loads((o/'admission-inverse.json').read_bytes());current=(o/'admission.py').read_text();basis=(o/'basis-admission.py').read_text();reverse=current
for e in reversed(inv['edits']):need(reverse.count(e['after'])==e['count'],'exact admission inverse count');reverse=reverse.replace(e['after'],e['before'])
need(reverse==basis and pin(current.encode())==inv['derived'] and pin(basis.encode())==inv['original'],'whole original cold admission preserved')
save(o/'config.json',q['config']);driver=Path(q['driver']);need(pin(driver.read_bytes())==q['driver_pin'],'entire already frozen native observer');frozen[str(driver)]=q['driver_pin']
p=Path(q['process']);need(pin(p.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process supervisor');sp=importlib.util.spec_from_file_location('pure_type_original_process',p);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
logs=o/'process';logs.mkdir();argv=[sys.executable,'-I','-S','-B',str(driver),'--config',str(o/'config.json'),'--output',str(o/'actual')];save(logs/'request.json',dict(argv=argv,cwd=str(o),timeout_seconds=1500));r=P.execute(argv,logs,1500,cwd=o,mirror_stderr=True);save(logs/'terminal.json',r)
for ch in ('stdout','stderr'):need(pin((logs/('runner.'+ch)).read_bytes())==dict(bytes=r[ch+'_bytes'],sha256=r[ch+'_sha256']),'complete actual native observer stream')
for path,w in frozen.items():need(pin(Path(path).read_bytes())==w,'all complete native source inputs unchanged')
result=dict(status='PASS_ACTUAL_NATIVE_PURETYPE_4608_AND_CONTROLS' if r['exit_code']==0 else 'FAIL_ACTUAL_NATIVE_PURETYPE_PRESERVED',process=r,source_index=q['config']['source_index'],config=pin((o/'config.json').read_bytes()),native_executed=True,Torch_executed=False,strict_Torch_qualified=False)
p=o/'actual/report.json'
if p.exists():
 result['report']=pin(p.read_bytes());v=json.loads(p.read_bytes());result['native_summary']={k:v.get(k) for k in ('status','matrix_observations','family_controls','frames','complete_Owner_endpoints','error','repeated_semantics','protocol_boundaries','frame_boundaries','foreign_interleaved_refusals')}
save(o/'suite-summary.json',result);print(json.dumps(result,sort_keys=True),flush=True);raise SystemExit(int(r['exit_code']!=0))

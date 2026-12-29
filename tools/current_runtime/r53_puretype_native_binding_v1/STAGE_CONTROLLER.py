import hashlib,importlib.util,json,sys
from pathlib import Path
q=json.load(sys.stdin)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
o=Path(q['output']);o.mkdir(parents=True,exist_ok=False);save(o/'stage-request.json',q);frozen={}
for f in q['inputs']:
 p=Path(f['path']);b=p.read_bytes();need(pin(b)=={k:f[k] for k in ('bytes','sha256')},'whole bound R53 control input')
 if p.suffix=='.py':compile(b,str(p),'exec')
 frozen[str(p)]=pin(b)
inv=json.loads(Path(q['observer_inverse']).read_bytes())
need(inv['schema']=='heptatorch.r53.puretype.observer-current-binding.whole-inverse.v1' and inv['original_observer_implementation_unchanged'] is True and inv['original_owner25_unchanged'] is True and len(inv['rows'])==2,'complete original observer source relationship')
need([x['relative'] for x in inv['rows']]==['basis-entry-contracts.json','source-index.json'],'exact two binding-only changes')
for item in inv['rows']:
 for role in ('before','after'):need(pin(item[role]['utf8'].encode())=={k:item[role][k] for k in ('bytes','sha256')},'whole before/after binding bytes')
 need((Path(q['observer'])/item['relative']).read_bytes()==item['after']['utf8'].encode(),'current observer data binds exact endpoint')
 need((Path(q['original_observer'])/item['relative']).read_bytes()==item['before']['utf8'].encode(),'old observer source retained completely')
old_index=json.loads(inv['rows'][1]['before']['utf8']);new_index=json.loads(inv['rows'][1]['after']['utf8'])
need(old_index['schema']==new_index['schema'] and set(old_index['files'])==set(new_index['files']),'original complete observer population')
need([n for n in old_index['files'] if old_index['files'][n]!=new_index['files'][n]]==['basis-entry-contracts.json'],'only entry binding row changes')
need(new_index['files']['basis-entry-contracts.json']==pin(inv['rows'][0]['after']['utf8'].encode()),'exact current complete entry bodies')
need(pin((Path(q['original_observer'])/'native.py').read_bytes())==q['driver_pin'],'original observer algorithm unchanged')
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

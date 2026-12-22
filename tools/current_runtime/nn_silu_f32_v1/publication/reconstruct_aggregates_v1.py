import pathlib,json,hashlib,stat,os,ast
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid');F7=F[:7]
P=pathlib.Path('/var/tmp/HeptaTorch-silu376-publication-r36-v1');S=P/'snapshot-v1';R=P/'exact-byte-recovery-v1';out=P/'aggregate-recovery-v1';out.mkdir(mode=0o700)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return {k:getattr(s,k) for k in F}
def read(p,w=None,identity=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before and len(b)==before['st_size']
 if w is not None:assert pin(b)=={k:w[k] for k in ('bytes','sha256')},str(p)
 if identity is not None:assert before==identity,('current identity changed',str(p))
 return b,before
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return {'path':str(p),**pin(b),'physical9':ph(p)}
def normal(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
obs=json.loads(read(S/'source-observations.json',{'bytes':8302766,'sha256':'4b37c7500e8da89c6ef2bef368f10ed92d9715a2ea7734d904956e5c60944562'})[0])
recovery=json.loads(read(R/'report.json',{'bytes':2877437,'sha256':'a79e90e06d07941f2fc0013ff53cfcd795d9765e1bd540f593ac1399918b6328'})[0])
frozen={r['source']:r for r in json.loads(read(S/'frozen-source-rows.json',{'bytes':4868576,'sha256':'03553c19fed7f709fae174bb01022e53669aa4cb334108e0dcffcc1f974ee304'})[0])['files']}
mapping={r['source']:r['snapshot'] for r in obs['files']}
for r in recovery['files']:assert r['source'] not in mapping;mapping[r['source']]=r['recovered']
assert len(mapping)==6601 and len(recovery['unresolved'])==3
used={}
def source(name):
 r=frozen[name];copy=mapping[name];b,current=read(pathlib.Path(copy['path']),r,copy['physical9'])
 assert stat.S_IMODE(current['st_mode'])==r['mode'];used[name]={'bytes':r['bytes'],'sha256':r['sha256'],'current_path':copy['path'],'current_physical9':current,'historical_physical':r['physical']};return b
base='/var/tmp/HeptaTorch-silu-f32-v1'
runner=source(base+'/frozen-v1/source/run.py');assert pin(runner)=={'bytes':7483,'sha256':'6da1d065a055075dd4e59542f3007f6e22cd182010b1c8c62afacd6a0d03aa35'}
tree=ast.parse(runner);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='enc'];assert len(nodes)==1
enc_source=ast.get_source_segment(runner.decode(),nodes[0]);scope={'json':json};exec(compile(enc_source,'frozen_silu_enc_only','exec'),scope);enc=scope['enc']
plan=json.loads(source(base+'/frozen-v1/source/frozen-plan.json'));assert len(plan['cases'])==376 and len({r['id'] for r in plan['cases']})==376
native=base+'/candidate-v1/qualification-v1/native';wire=base+'/candidate-v1/qualification-v1/wire'
records=[]
for case in plan['cases']:records.append(json.loads(source(native+'/cases/'+case['id']+'/observation.json')))
aggregate=enc(records);targets=[native+'/case-results.json',wire+'/case-results.json']
assert all(pin(aggregate)=={k:frozen[t][k] for k in ('bytes','sha256')} for t in targets)
before_name=wire+'/inputs-before.json';before=json.loads(source(before_name));assert len(before)==16;after=dict(before)
for path,value in before.items():
 r=frozen[path];assert value=={'bytes':r['bytes'],'sha256':r['sha256'],'physical':{k:int(r['physical'][k]) for k in F7}}
 source(path)
for case in plan['cases']:
 prefix=native+'/cases/'+case['id']
 paths=[prefix+'/trace/'+name for name in ('requests.frames.bin','responses.frames.bin','frames.jsonl','transport.json','stderr.bin','stdout-after-responses.bin')]+[prefix+'/observation.json']
 for path in paths:
  source(path);r=frozen[path];row={'bytes':r['bytes'],'sha256':r['sha256'],'physical':{k:int(r['physical'][k]) for k in F7}}
  assert path not in after or after[path]==row;after[path]=row
assert len(after)==2648
ledger=enc(after);ledger_target=wire+'/inputs-after.json'
print(json.dumps({'phase':'derived-original-byte-pins','aggregate':pin(aggregate),'ledger':pin(ledger),'cases':len(records),'historical_input_records':len(after)},sort_keys=True),flush=True)
assert pin(ledger)=={k:frozen[ledger_target][k] for k in ('bytes','sha256')}
copies=[]
for target,body in [(t,aggregate) for t in targets]+[(ledger_target,ledger)]:
 r=frozen[target];copy=write(out/'inputs'/r['path'],body,r['mode']);copies.append({'source':target,'historical_physical':r['physical'],'recovered':copy})
for name,row in used.items():b,current=read(pathlib.Path(row['current_path']),row,row['current_physical9'])
for r in copies:
 b,current=read(pathlib.Path(r['recovered']['path']),r['recovered'],r['recovered']['physical9'])
result={'schema':'heptatorch.silu376.exact-original-aggregate-reconstruction.v1','status':'ALL_THREE_ORIGINAL_FILE_HASHES_MATCH','frozen_source_rows':{'bytes':4868576,'sha256':'03553c19fed7f709fae174bb01022e53669aa4cb334108e0dcffcc1f974ee304'},'encoder_source':enc_source,'encoder_origin':{'bytes':7483,'sha256':'6da1d065a055075dd4e59542f3007f6e22cd182010b1c8c62afacd6a0d03aa35'},'per_case_observations':376,'historical_initial_input_records':16,'historical_final_input_records':2648,'historical_identity_is_data_not_current_stat':True,'all_generated_bytes_equal_frozen_original_pins':True,'files':copies,'used_inputs':used,'new_native_Torch_compiler_execution':False,'new_observer_execution':False,'old_directories_backfilled_or_modified':False}
pin_report=write(out/'report.json',normal(result))
print(json.dumps({'status':result['status'],'report':{k:pin_report[k] for k in ('path','bytes','sha256')},'restored_files':[{k:r['recovered'][k] for k in ('path','bytes','sha256')} for r in copies]},sort_keys=True))

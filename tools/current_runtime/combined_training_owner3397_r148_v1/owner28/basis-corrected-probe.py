"""Compare excluded Owner paths on identical runtime objects with the original reader."""
from pathlib import Path
import gzip, hashlib, importlib.util, json, math, stat, struct, sys, traceback

def need(ok, message):
 if not ok: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary single-link input')
 raw=path.read_bytes();b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')),'stable entire input')
 return raw
def save(path,value):
 with path.open('x') as f: f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original observer')
config_raw=read(sys.argv[1]);C=json.loads(config_raw);R=Path(C['root']);R.mkdir(exist_ok=False)
B=Path(C['observer']);inputs={str(Path(sys.argv[1])):pin(config_raw)}
index_raw=read(C['observer_index']);need(pin(index_raw)==C['observer_index_pin'],'complete unchanged original observer index')
index=json.loads(index_raw)
need({p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file()}==set(index),'complete original observer file census')
for name,want in index.items():
 path=B/name;need(pin(read(path))==want,'whole unchanged observer '+name);inputs[str(path)]=want
inputs[C['observer_index']]=C['observer_index_pin']
O=load(B/'owner.py','original_r145_complete_owner_observer')
builds={}
for name,item in C['builds'].items():
 d=Path(item['path']);n=json.loads(read(d/'build.json'))
 for filename,want in item['pins'].items():
  need(pin(read(d/filename))==want,'complete native input '+name+'/'+filename);inputs[str(d/filename)]=want
 need(n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3340 and n['all_inputs_unchanged'] and not n['objects_reused'],'actual cold native metadata')
 need(n['source_sha256']==C['source']['sha256'] and item['pins']['runtime.hepta']==C['source'] and n['native_sha256']==item['pins']['heptatorch']['sha256'],'same complete R145 runtime and exact image')
 need(n['units'][-1]['source_sha256']==item['owner_sha256'],'complete selected Owner unit')
 builds[name]=d
need(set(builds)=={'original','current'},'exact original/current pair')
need(read(builds['original']/'runtime.hepta')==read(builds['current']/'runtime.hepta'),'whole runtime bytes identical')
control_raw=read(C['control_report']);need(pin(control_raw)==C['control_report_pin'],'complete original control build report')
control=json.loads(control_raw)
need(control['status']=='PASS_SAME_RUNTIME_ORIGINAL_OWNER_CONTROL' and control['all_inputs_unchanged'] and control['source']==C['source'],'completed independent original-Owner control')
for product in control['same_runtime_and_rng_products']:
 need(read(builds['original']/product['path'])==read(builds['current']/product['path']),'every runtime and RNG native object identical')
inputs[C['control_report']]=C['control_report_pin']
save(R/'config.json',C)

def observe(binary,out,spec):
 o=O.Observer(binary,out,O.wire,O.memory,O.life)
 row=dict(name=spec['name'],spec=spec,status='FAIL',error=None,events=[],snapshots={})
 handles=[]
 def create(shape,values,requires):
  value=dict(dtype=0,shape=shape,values=values,requires=requires)
  token,created=o.create(value);handles.extend(created);actual=o.tensor(token);O.P.literal(value,actual)
  return token
 def snapshot(name,token): row['snapshots'][name]=o.tensor(token);return row['snapshots'][name]
 def gradient(name,token):
  g=o.one((91,token))['value']
  if g: handles.append(g);snapshot(name,g)
  else: row['snapshots'][name]=None
  return g
 def clear(token): need(o.one((92,token,0))['value']==1,'original public gradient clear')
 def event(label,commands):
  before=o.after['bytes'];status,records=o.issue(O.wire.packet(commands),label);after=o.after['bytes']
  result=dict(label=label,status=status,records=[dict(opcode=x['opcode'],value=x['value'],payload_hex=x['payload'].hex(),payload_u64=list(struct.unpack('<4Q',x['payload'])) if x['opcode']==58 else None) for x in records],before=pin(before),after=pin(after),complete_Owner_equal=before==after)
  row['events'].append(result);return status,records,result
 def partial(label,root,seed,retain=0,expected=None):
  status,records,result=event(label,[(58,root,seed,retain)])
  need(status==0 and len(records)==1 and records[0]['opcode']==58,'complete original partial transport')
  payload=list(struct.unpack('<4Q',records[0]['payload']))
  need(records[0]['value']==payload[0],'partial return code equals payload code')
  if expected is not None: need(payload==expected,'literal traversal result '+label)
  return result
 try:
  need(o.one((53,))['value']==1,'whole Owner before inputs')
  count=math.prod(spec['shape']);values=([-1.0,-0.5,-0.25,0.125,0.25,0.5,1.0,2.0]*count)[:count]
  seeds=([0.3,-0.7,1.1,-1.3,3.14,0.123456789,-0.987654321,1.0000001192092896]*count)[:count]
  a=create(spec['shape'],values,1);seed=create(spec['shape'],seeds,0)
  initial=O.life.capture(O.memory,o.after['bytes']);row['initial_lifetime']=initial
  root=o.one((3,spec['kind'],a))['value'];handles.append(root);snapshot('forward',root)
  mode=spec['mode']
  if mode=='retained_after_free':
   need(o.one((93,root))['value']==1 and o.one((94,root))['value']==1,'original retain_grad registration')
   need(snapshot('retained_root',root)['retains_grad'],'original retained flag visible')
  if mode=='seed_shape_error':
   badseed=create([count+1],[1.0]*(count+1),0)
   status,records,result=event('seed-shape-error',[(58,root,badseed,0)])
   need(status!=0 and not records and result['complete_Owner_equal'],'wrong-size seed retains complete original rollback')
   need(gradient('refused_leaf_gradient',a)==0,'seed refusal creates no leaf binding')
  elif mode=='successful_partial':
   partial('live-partial',root,seed,0,[0,2,1,0])
   need(gradient('leaf_gradient',a)!=0,'live partial publishes actual gradient');clear(a)
  else:
   partial('initial-freeing-partial',root,seed,0,[0,2,1,0])
   need(gradient('first_leaf_gradient',a)!=0,'initial partial publishes leaf gradient');clear(a)
   if mode=='retained_after_free':
    need(gradient('retained_before_freed',root)!=0,'retained root publishes first seed')
    result=partial('retained-root-after-free',root,seed,0,[10,0,0,spec['kind']])
    need(not result['complete_Owner_equal'],'retained root effects are committed before partial Saved failure')
    need(gradient('retained_after_freed',root)!=0,'retained root binding survives partial failure')
    need(row['snapshots']['retained_before_freed']['logical_hex']!=row['snapshots']['retained_after_freed']['logical_hex'],'retained hook accumulates before partial failure')
    clear(root)
   elif mode=='nonempty_partial':
    outer=o.one((3,spec['kind'],root))['value'];handles.append(outer);snapshot('new_outer',outer)
    result=partial('nonempty-partial-before-freed-parent',outer,seed,0,[10,1,0,spec['kind']])
    need(not result['complete_Owner_equal'],'nonempty partial effects remain committed')
   elif mode=='mixed_freed_then_retain':
    status,records,result=event('mixed-freed-then-retain',[(58,root,seed,0),(93,root)])
    need(status==0 and len(records)==1 and records[0]['opcode']==58 and list(struct.unpack('<4Q',records[0]['payload']))==[10,0,0,spec['kind']],'original entry stops the remaining frame after nonzero partial result')
    need(o.one((94,root))['value']==0 and not snapshot('mixed_retained_root',root)['retains_grad'],'the unexecuted later retain_grad command has no effect')
   elif mode=='mixed_retain_then_freed':
    status,records,result=event('mixed-retain-then-freed',[(93,root),(58,root,seed,0)])
    need(status==0 and [x['opcode'] for x in records]==[93,58] and records[0]['value']==1 and list(struct.unpack('<4Q',records[1]['payload']))==[10,0,0,spec['kind']],'whole mixed retained response')
    need(o.one((94,root))['value']==1 and gradient('mixed_retained_gradient',root)!=0,'earlier mixed-frame retention and hook persist')
    clear(root)
   elif mode=='ordinary_after_free':
    status,records,result=event('ordinary-after-free',[(57,root,seed,0)])
    need(status==10 and not records and result['complete_Owner_equal'],'unchanged ordinary57 runtime error and full rollback')
   else: raise ValueError('unknown frozen control mode')
   need(gradient('leaf_after_control',a)==0,'partial stopped before previously freed leaf')
  snapshot('seed_after',seed)
  while handles: o.release(handles.pop())
  need(o.one((53,))['value']==1,'whole Owner after all public releases')
  row['final_lifetime']=O.life.finish(O.memory,o.after['bytes'],initial)
  row['status']='PASS_COMPLETE_ORIGINAL_OBSERVER'
 except BaseException: row['error']=traceback.format_exc()
 finally:
  while handles:
   try: o.release(handles.pop())
   except BaseException: row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
  try: o.finish()
  except BaseException: row['finish_error']=traceback.format_exc();row['status']='FAIL'
  row.update(frames=len(o.frames),complete_Owner_endpoints=2*len(o.frames),actual_pid=o.s.pid,native_exit_code=o.s.exit_code)
  if o.s.exit_code!=0: row['status']='FAIL'
  save(out/'report.json',row)
 return row,o.frames

rows=[];result=dict(schema='heptatorch.owner.excluded-paths-paired-controls.r146.v1',status='FAIL',error=None,default_runtime_promoted=False,global_registry_counts_changed=False,full_pytorch_rewrite_complete=False,host_expected_numeric_values_computed=False)
try:
 for i,spec in enumerate(C['cases']):
  pair={};frames={};caseout=R/('%03d'%i);caseout.mkdir()
  for name in ('original','current'): pair[name],frames[name]=observe(builds[name]/'heptatorch',caseout/name,spec)
  differences=[]
  if any(v['status']!='PASS_COMPLETE_ORIGINAL_OBSERVER' for v in pair.values()): differences.append('original assertions or lifecycle')
  for key in ('events','snapshots','initial_lifetime','final_lifetime','frames','complete_Owner_endpoints'):
   if pair['original'].get(key)!=pair['current'].get(key): differences.append(key)
  if len(frames['original'])!=len(frames['current']): differences.append('frame census')
  else:
   for j,(old,new) in enumerate(zip(frames['original'],frames['current'])):
    for key in ('label','request','response','status'):
     if old[key]!=new[key]: differences.append('frame '+str(j)+' '+key)
    for end in ('before','after'):
     x=gzip.decompress(read(old[end]['archive']['path']));y=gzip.decompress(read(new[end]['archive']['path']))
     need(pin(x)==old[end]['raw'] and pin(y)==new[end]['raw'],'entire original Owner archive identities')
     if x!=y: differences.append('frame '+str(j)+' '+end+' complete Owner bytes')
  for filename in ('requests.frames.bin','responses.frames.bin'):
   if read(caseout/'original'/'raw'/filename)!=read(caseout/'current'/'raw'/filename): differences.append(filename)
  row=dict(name=spec['name'],status='PASS_WHOLE_PAIRED_CONTROL' if not differences else 'FAIL',differences=differences,observations=pair)
  rows.append(row)
  print(json.dumps(dict(index=i,name=spec['name'],status=row['status'],differences=differences,errors={k:v['error'] for k,v in pair.items()})),flush=True)
 need(all(pin(read(p))==want for p,want in inputs.items()),'every original source and actual binary input unchanged')
 failures=[row['name'] for row in rows if row['status']!='PASS_WHOLE_PAIRED_CONTROL']
 result.update(status='PASS_COMPLETE_EXCLUDED_OWNER_CONTROLS' if not failures else 'FAIL',cases=len(rows),failed_cases=failures,rows=rows,all_inputs_unchanged=True,frames=sum(v['frames'] for r in rows for v in r['observations'].values()),complete_Owner_endpoints=sum(v['complete_Owner_endpoints'] for r in rows for v in r['observations'].values()))
except BaseException: result['error']=traceback.format_exc()
result['inputs']=inputs
save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','cases','failed_cases','frames','complete_Owner_endpoints','error')}),flush=True)
raise SystemExit(result['status']!='PASS_COMPLETE_EXCLUDED_OWNER_CONTROLS')

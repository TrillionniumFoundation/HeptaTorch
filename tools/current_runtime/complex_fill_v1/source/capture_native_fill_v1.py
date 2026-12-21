"""Capture or replay all requests for the fixed ordinary complex fill44 plan."""
import argparse,hashlib,importlib,json,os,stat,struct,sys,time
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
PLAN={'bytes':46357,'sha256':'97052502c3493ae1894fe2cc6b30b5d4062730e6a0c54c03952023f77efbb527'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes()
 assert all(getattr(s,k)==getattr(p.lstat(),k) for k in ATTRS)
 return {**pin(b),'physical':{k:getattr(s,k) for k in ATTRS}}
def save(p,value):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:
  raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
def scalar(spec):
 kind=spec['kind']
 if kind=='complex':return complex(struct.unpack('<d',bytes.fromhex(spec['real64_le']))[0],struct.unpack('<d',bytes.fromhex(spec['imag64_le']))[0])
 if kind=='real':return struct.unpack('<d',bytes.fromhex(spec['real64_le']))[0]
 if kind in ('bool','int','list','string','none'):return spec['value']
 if kind=='tuple':return tuple(spec['value'])
 raise AssertionError(kind)
def observation(t):
 m=t.metadata()
 return {'dtype':m.dtype.name,'shape':list(m.shape),'strides':list(m.strides),'numel':m.numel,'requires_grad':m.requires_grad,'is_leaf':m.is_leaf,'storage_offset_bytes':m.storage_offset_bytes,'storage_bytes':m.storage_bytes,'version':m.version,'storage_token':m.storage_id,'values_le_hex':t.to_bytes().hex(),'native_handle':t._handle,'native_version_id':m.version_id,'native_incarnation':m.incarnation}
def snapshot(nodes):
 states={k:observation(t) for k,t in nodes.items()};names=list(states)
 relations=[{'left':a,'right':b,'same_storage':states[a]['storage_token']==states[b]['storage_token']} for i,a in enumerate(names) for b in names[i+1:]]
 versions=[{'left':a,'right':b,'same_version':states[a]['native_version_id']==states[b]['native_version_id']} for i,a in enumerate(names) for b in names[i+1:]]
 return {'tensors':states,'storage_relations':relations,'native_version_relations':versions}
def capture(spec,ht,image,image_pin,trace):
 row={'id':spec['id'],'name':spec['name'],'events':[],'audits':[],'cleanup_errors':[]};owned=[]
 with ht.TensorSession(image,expected_sha256=image_pin['sha256'],trace_directory=trace) as session:
  try:
   root=session.from_bytes(bytes.fromhex(spec['input_le_hex']),spec['shape'],dtype=getattr(ht,spec['dtype']));owned.append(root);nodes={'root':root}
   for view in spec['views']:
    parent=nodes[view['parent']]
    if view['op']=='transpose':t=parent.transpose(*view['dims'])
    elif view['op']=='permute':t=parent.permute(*view['dims'])
    elif view['op']=='as_strided':t=parent.as_strided(view['shape'],view['strides'],view['offset'])
    else:raise AssertionError(view['op'])
    nodes[view['name']]=t;owned.append(t)
   row['before_release']=snapshot(nodes)
   for name in spec['release_before_fill']:
    nodes.pop(name).release();row['events'].append({'operation':'drop_public_reference','name':name,'after':snapshot(nodes)})
    row['audits'].append({'stage':'release-before-fill','result':session.audit()})
   for value in spec['fills']:
    event={'operation':'fill_','target':spec['target'],'value':value,'before':snapshot(nodes)}
    try:
     result=nodes[spec['target']].fill_(scalar(value));event.update(outcome='RETURNED',return_is_target=result is nodes[spec['target']])
    except Exception as error:
     event.update(outcome='RAISED',exception={'type':type(error).__name__,'message':str(error)})
     if isinstance(error,ht.NativeError):event['exception']['native_status']=error.status
    event['after']=snapshot(nodes);row['events'].append(event)
    row['audits'].append({'stage':'after-fill','result':session.audit()})
   row['final']=snapshot(nodes);row['status']='CAPTURED'
  except Exception as error:
   row.update(status='CAPTURE_FAILED',exception={'type':type(error).__name__,'message':str(error)})
   if isinstance(error,ht.NativeError):row['exception']['native_status']=error.status
  finally:
   for t in reversed(owned):
    if not t._released:
     try:t.release()
     except Exception as error:row['cleanup_errors'].append({'type':type(error).__name__,'message':str(error)})
   row['audits'].append({'stage':'after-release-all','result':session.audit()})
 terminal=json.loads((trace/'transport.json').read_bytes())
 assert terminal['exit_code']==0 and terminal['clean_eof'] and terminal['process_stopped'] and terminal['error'] is None and not terminal['cleanup_errors']
 assert terminal['attempted_frames']==terminal['completed_frames'] and terminal['binary_before']==terminal['binary_after']==image_pin
 assert (trace/'stderr.bin').read_bytes()==(trace/'stdout-after-responses.bin').read_bytes()==b''
 row['terminal']={'exit_code':0,'clean_eof':True,'frames':terminal['completed_frames']};return row

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ['bindings','image','source','build','plan','output']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--replay',type=Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);files=sorted(a.bindings.glob('*.py'));assert len(files)==11
 own=Path(__file__).resolve();replay_source=own.parent/'wire_replay_v1.py'
 paths=files+[a.image,a.source,a.build,a.plan,own,replay_source];before={str(p.resolve()):identity(p) for p in paths};save(a.output/'inputs-before.json',before)
 assert pin(a.plan.read_bytes())==PLAN;plan=json.loads(a.plan.read_bytes());assert len(plan['cases'])==44
 image_pin=pin(a.image.read_bytes());build=json.loads(a.build.read_bytes())
 assert build['native_sha256']==image_pin['sha256'] and build['native_bytes']==image_pin['bytes'] and build['source_sha256']==pin(a.source.read_bytes())['sha256']
 sys.path.insert(0,str(a.bindings.parent));ht=importlib.import_module('heptatorch');N=importlib.import_module('heptatorch._native');tm=importlib.import_module('heptatorch._tensor')
 assert Path(ht.__file__).resolve().parent==a.bindings.resolve()
 sys.path.insert(0,str(own.parent));replayer=importlib.import_module('wire_replay_v1');assert Path(replayer.__file__).resolve()==replay_source
 replayer.N=N;replayer.pin=pin;replayer.identity=identity;replayer.REPLAY_INPUTS={}
 if a.replay:
  import subprocess
  def forbidden(*args,**kwargs):raise AssertionError('wire replay must not launch a process')
  subprocess.Popen=forbidden;tm.NativeSession=replayer.Replay
 started=time.monotonic();rows=[]
 for spec in plan['cases']:
  d=a.output/'cases'/spec['id'];d.mkdir(parents=True,exist_ok=False);trace=(a.replay or a.output)/'cases'/spec['id']/'trace'
  row=capture(spec,ht,a.image,image_pin,trace);save(d/'observation.json',row);rows.append(row)
  if a.replay:
   old=a.replay/'cases'/spec['id']/'observation.json';replayer.REPLAY_INPUTS[str(old.resolve())]=identity(old);assert row==json.loads(old.read_bytes()),spec['id']
 after={str(p.resolve()):identity(p) for p in paths};save(a.output/'inputs-after.json',after);assert before==after
 for path,old in replayer.REPLAY_INPUTS.items():assert identity(Path(path))==old
 save(a.output/'replay-inputs.json',replayer.REPLAY_INPUTS)
 report={'schema':'heptatorch.complex-fill.native-capture.v1','cases':len(rows),'captured':sum(r['status']=='CAPTURED' for r in rows),'fill_returns':sum(e.get('outcome')=='RETURNED' for r in rows for e in r['events']),'fill_exceptions':sum(e.get('outcome')=='RAISED' for r in rows for e in r['events']),'frames':sum(r['terminal']['frames'] for r in rows),'observations':rows,'image':image_pin,'source':pin(a.source.read_bytes()),'plan':PLAN,'worker':pin(own.read_bytes()),'all_inputs_unchanged':True,'all_recorded_requests_and_observations_replayed':bool(a.replay),'replay_input_count':len(replayer.REPLAY_INPUTS),'native_executed':not bool(a.replay),'torch_executed':False,'source33_qualified':False,'default_changed':False,'elapsed_seconds':time.monotonic()-started}
 report['status']='CAPTURE_COMPLETE' if report['captured']==44 else 'CAPTURE_FAILED';save(a.output/'report.json',report)
 print(json.dumps({k:v for k,v in report.items() if k!='observations'},sort_keys=True));assert report['captured']==44
 assert all(not r['cleanup_errors'] and all(a['result'] for a in r['audits']) for r in rows)

if __name__=='__main__':main()


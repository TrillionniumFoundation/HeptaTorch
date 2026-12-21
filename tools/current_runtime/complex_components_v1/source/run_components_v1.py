"""Actual or complete offline-wire replay of the frozen ordinary component matrix."""
import argparse, hashlib, importlib, json, math, os, stat, struct, sys, time
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes();assert all(getattr(s,k)==getattr(p.lstat(),k) for k in ATTRS)
 return {**pin(b),'physical':{k:getattr(s,k) for k in ATTRS}}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:
  b=(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def error(e,ht):
 r={'type':type(e).__name__,'message':str(e)}
 if isinstance(e,ht.NativeError):r['native_status']=e.status
 return r
def observe(nodes):
 out={}
 for name,t in nodes.items():
  m=t.metadata();out[name]={'dtype':m.dtype.name,'shape':list(m.shape),'strides':list(m.strides),'numel':m.numel,'storage_offset_bytes':m.storage_offset_bytes,'storage_bytes':m.storage_bytes,'version':m.version,'requires_grad':m.requires_grad,'is_leaf':m.is_leaf,'values_le_hex':t.to_bytes().hex(),'storage_token':m.storage_id,'version_token':m.version_id,'handle':t._handle,'incarnation':m.incarnation}
  if m.dtype.name in ('float32','float64'):out[name]['grad_is_none']=t.grad is None
 return out
def match(actual,expected):
 assert set(actual)==set(expected),(set(actual),set(expected));checks=0
 for name,want in expected.items():
  got=actual[name]
  for key,value in want.items():assert got[key]==value,(name,key,got[key],value);checks+=1
  if 'grad_is_none' in got:assert got['grad_is_none'];checks+=1
 names=list(actual)
 for i,a in enumerate(names):
  for b in names[i+1:]:
   assert actual[a]['storage_token']==actual[b]['storage_token'],(a,b,'Storage')
   assert actual[a]['version_token']==actual[b]['version_token'],(a,b,'Version');checks+=2
 return checks
def one(spec,ht,tm,N,image,image_pin,trace):
 row={'id':spec['id'],'group':spec['group'],'events':[],'audits':[],'cleanup_errors':[],'checks':0};owned=[];nodes={}
 with ht.TensorSession(image,expected_sha256=image_pin['sha256'],trace_directory=trace) as session:
  def audit(stage):
   try:
    result=session.audit();row['audits'].append({'stage':stage,'result':result});assert result
   except Exception as e:
    row['audits'].append({'stage':stage,'error':error(e,ht)});raise
  def reject(fn,status):
   try:fn()
   except ht.NativeError as e:
    assert e.status==status,('expected rejection status',status,e.status);return error(e,ht)
   raise AssertionError('operation unexpectedly succeeded')
  try:
   r=spec['root'];dtype=getattr(ht,r['dtype']);raw=bytes.fromhex(r['raw'])
   if spec['initial']=='same_frame':
    result=session.native.request([tm._literal(raw,tuple(r['shape']),dtype,False,command_count=3),(3,60125,N.reference(1),1),(41,N.reference(1))])
    t=session._wrap(result[1]);nodes['component']=t;owned.append(t);row['events'].append({'operation':'literal_component_release_same_frame','result_count':len(result)})
   else:
    t=session.from_bytes(raw,r['shape'],dtype=dtype);nodes['root']=t;owned.append(t)
   for step in spec['steps']:
    op=step['op'];event={'operation':op,'spec':{k:v for k,v in step.items() if k!='expected'}};row['events'].append(event)
    if op=='component':
     t=getattr(nodes[step['parent']],'imag' if step['lane'] else 'real');nodes[step['name']]=t;owned.append(t)
    elif op=='view':
     parent=nodes[step['parent']]
     t=parent.transpose(*step['dims']) if step['kind']=='transpose' else parent.as_strided(step['shape'],step['strides'],step['offset'])
     nodes[step['name']]=t;owned.append(t)
    elif op=='release':nodes.pop(step['name']).release();audit('public-release')
    elif op=='observe':
     event['observation']=observe(nodes);row['checks']+=match(event['observation'],step['expected']);audit(step['label'])
    elif op=='fill_real':
     t=nodes[step['target']];response=session.native.command(163,1,1,t._handle,int.from_bytes(bytes.fromhex(step['word']),'little'))
     assert response.value==t._handle and not response.payload;row['checks']+=2;event['public_handle_preserved']=True
    elif op=='fill_complex':
     t=nodes[step['target']];words=struct.unpack('<ff' if t.dtype==ht.complex64 else '<dd',bytes.fromhex(step['word']));assert t.fill_(complex(*words)) is t;row['checks']+=1
    elif op=='false_noop':
     before=observe(nodes);assert nodes[step['target']].requires_grad_(False) is nodes[step['target']];after=observe(nodes);assert before==after;row['checks']+=2;event.update(before=before,after=after)
    elif op in ('late_true','bad_component','rollback'):
     before=observe(nodes)
     if op=='late_true':fn=lambda:nodes[step['target']].requires_grad_(True)
     elif op=='bad_component':fn=lambda:session.native.command(3,60125,nodes[step['target']]._handle,step['lane'],step['reserved'])
     else:fn=lambda:session.native.request([(163,1,1,nodes[step['target']]._handle,int.from_bytes(bytes.fromhex(step['word']),'little')),(3,60125,nodes[step['root']]._handle,2)])
     event['exception']=reject(fn,step['status']);after=observe(nodes);assert before==after;row['checks']+=2;event.update(before=before,after=after);audit('rejection-atomicity')
    else:raise AssertionError(op)
   row['status']='PASS'
  except Exception as e:row.update(status='FAIL',exception=error(e,ht))
  finally:
   for t in reversed(owned):
    if not t._released:
     try:t.release()
     except Exception as e:row['cleanup_errors'].append(error(e,ht))
   try:audit('all-public-released')
   except Exception as e:row.update(status='FAIL');row['cleanup_errors'].append(error(e,ht))
 terminal=json.loads((trace/'transport.json').read_bytes())
 assert terminal['exit_code']==0 and terminal['clean_eof'] and terminal['process_stopped'] and terminal['error'] is None and not terminal['cleanup_errors']
 assert terminal['attempted_frames']==terminal['completed_frames'] and terminal['binary_before']==terminal['binary_after']==image_pin
 assert (trace/'stderr.bin').read_bytes()==(trace/'stdout-after-responses.bin').read_bytes()==b''
 row['terminal']={'exit_code':0,'clean_eof':True,'frames':terminal['completed_frames']};return row
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('bindings','image','source','build','matrix','output'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--matrix-sha256',required=True);p.add_argument('--replay',type=Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);files=sorted(a.bindings.glob('*.py'));assert len(files)==11
 own=Path(__file__).resolve();replay_source=own.parent/'wire_replay_v1.py';paths=files+[a.image,a.source,a.build,a.matrix,own,replay_source]
 before={str(p.resolve()):identity(p) for p in paths};save(a.output/'inputs-before.json',before)
 matrix_raw=a.matrix.read_bytes();assert pin(matrix_raw)['sha256']==a.matrix_sha256;matrix=json.loads(matrix_raw);assert len(matrix['cases'])==matrix['population']==50
 image_pin=pin(a.image.read_bytes());build=json.loads(a.build.read_bytes());assert build['native_sha256']==image_pin['sha256'] and build['native_bytes']==image_pin['bytes'] and build['source_sha256']==pin(a.source.read_bytes())['sha256']
 sys.path.insert(0,str(a.bindings.parent));ht=importlib.import_module('heptatorch');N=importlib.import_module('heptatorch._native');tm=importlib.import_module('heptatorch._tensor');assert Path(ht.__file__).resolve().parent==a.bindings.resolve()
 sys.path.insert(0,str(own.parent));replayer=importlib.import_module('wire_replay_v1');assert Path(replayer.__file__).resolve()==replay_source
 replayer.N=N;replayer.pin=pin;replayer.identity=identity;replayer.REPLAY_INPUTS={}
 if a.replay:
  import subprocess
  def forbidden(*a,**k):raise AssertionError('offline replay cannot launch a process')
  subprocess.Popen=forbidden;tm.NativeSession=replayer.Replay
 rows=[];started=time.monotonic()
 for spec in matrix['cases']:
  d=a.output/'cases'/spec['id'];d.mkdir(parents=True,exist_ok=False);trace=(a.replay or a.output)/'cases'/spec['id']/'trace'
  row=one(spec,ht,tm,N,a.image,image_pin,trace);save(d/'observation.json',row);rows.append(row)
  if a.replay:
   old=a.replay/'cases'/spec['id']/'observation.json';replayer.REPLAY_INPUTS[str(old.resolve())]=identity(old);assert row==json.loads(old.read_bytes()),spec['id']
 after={str(p.resolve()):identity(p) for p in paths};save(a.output/'inputs-after.json',after);assert before==after
 for path,old in replayer.REPLAY_INPUTS.items():assert identity(Path(path))==old
 save(a.output/'replay-inputs.json',replayer.REPLAY_INPUTS)
 report={'schema':'heptatorch.complex-components.finite50-actual.v1','cases':50,'passed':sum(r['status']=='PASS' for r in rows),'frames':sum(r['terminal']['frames'] for r in rows),'checks':sum(r['checks'] for r in rows),'rows':rows,'image':image_pin,'source':pin(a.source.read_bytes()),'matrix':pin(matrix_raw),'worker':pin(own.read_bytes()),'all_inputs_unchanged':True,'all_wire_and_observations_consumed':bool(a.replay),'native_executed':not bool(a.replay),'new_torch_executed':False,'torch_noAD_prefix_cases':8,'analytic_cases':42,'late_component_AD_supported':False,'source33_qualified':False,'default_changed':False,'elapsed_seconds':time.monotonic()-started}
 report['status']='PASS' if report['passed']==50 else 'FAIL';save(a.output/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k!='rows'},sort_keys=True));assert report['passed']==50
if __name__=='__main__':main()

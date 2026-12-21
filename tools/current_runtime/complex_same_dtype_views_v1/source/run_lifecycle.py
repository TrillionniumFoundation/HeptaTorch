"""Exact same-dtype alias lifecycle; replay consumes every stored ordinary frame."""
import argparse,hashlib,importlib,json,math,os,stat,struct,sys,time
from pathlib import Path

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes();a=p.lstat();assert all(getattr(s,k)==getattr(a,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return {**pin(b),'physical':{k:getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write((json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode());f.flush();os.fsync(f.fileno())
def snap(t):
 m=t.metadata();return {'handle':t._handle,'shape':list(m.shape),'strides':list(m.strides),'numel':m.numel,'dtype':m.dtype.name,'requires_grad':m.requires_grad,'is_leaf':m.is_leaf,'incarnation':m.incarnation,'storage_id':m.storage_id,'version_id':m.version_id,'version':m.version,'storage_offset_bytes':m.storage_offset_bytes,'storage_bytes':m.storage_bytes,'raw_hex':t.to_bytes().hex()}

class Replay:
 def __init__(self,binary,**options):
  self.closed=False;self.folder=Path(options['trace_directory']);self.at=0;self.q=0;self.r=0
  self.terminal=self.read_json('transport.json');T=self.terminal
  assert T['exit_code']==0 and T['clean_eof'] and T['process_stopped'] and T['error'] is None
  assert not T['automatic_request_retry'] and not T['cleanup_errors']
  self.events=[json.loads(x) for x in self.read('frames.jsonl',T['frames.jsonl']).splitlines()]
  self.requests=self.read('requests.frames.bin',T['requests.frames.bin']);self.responses=self.read('responses.frames.bin',T['responses.frames.bin'])
  assert self.read('stderr.bin',T['stderr'])==self.read('stdout-after-responses.bin',T['stdout_after_responses'])==b''
  assert len(self.events)==T['attempted_frames']==T['completed_frames']
  assert T['binary_before']==T['binary_after']=={'bytes':Path(binary).stat().st_size,'sha256':options['expected_sha256']}
 def read(self,name,expected=None):
  p=self.folder/name;b=p.read_bytes();REPLAY_INPUTS[str(p.resolve())]=identity(p)
  if expected:assert pin(b)==expected
  return b
 def read_json(self,name):return json.loads(self.read(name))
 def request(self,commands):
  data=N.encode_packet(commands);assert self.at<len(self.events)
  e=self.events[self.at];assert e['frame']==self.at+1 and 'transport_error' not in e
  q=self.requests[self.q:self.q+e['request']['bytes']];r=self.responses[self.r:self.r+e['response']['bytes']]
  assert pin(q)==e['request'] and pin(r)==e['response']
  assert q[:8]==b'HTOWNR01' and struct.unpack_from('<Q',q,8)[0]+16==len(q)
  assert q[16:]==data,'complete request bytes differ during replay'
  assert r[:8]==b'HTOWNS01' and struct.unpack_from('<Q',r,8)[0]+16==len(r)
  assert struct.unpack_from('<Q',r,40)[0]==e['status']
  self.q+=len(q);self.r+=len(r);self.at+=1
  return N._parse_response(r[16:])
 def command(self,*command):return self.request([command])[0]
 def close(self):
  assert self.at==len(self.events) and self.q==len(self.requests) and self.r==len(self.responses),'unconsumed complete wire'
  self.closed=True
 def __enter__(self):return self
 def __exit__(self,*args):self.close()

def run_case(spec,ht,image,image_pin,trace,refusals):
 row={'id':spec['id'],'status':'PASS','observations':[],'released_handles':[],'audits':[],'checks':0,'refusals':[],'cleanup_errors':[]}
 width=8 if spec['dtype']=='complex64' else 16;original=bytes.fromhex(spec['raw_hex']);owned=[]
 def check(v,label):
  row['checks']+=1
  assert v,label
 def observe(label,t):
  x=snap(t);row['observations'].append({'label':label,**x});return x
 def release(t):
  if not t._released:
   h=t._handle;t.release();row['released_handles'].append(h)
 def audit(s):
  value=s.audit();row['audits'].append(value);check(value,'audit')
 def own(t):owned.append(t);return t
 def alias(label,t,shape,strides,offset):
  x=observe(label,t)
  for k,v in [('shape',shape),('strides',strides),('numel',math.prod(shape)),('storage_offset_bytes',offset*width),('dtype',spec['dtype']),('requires_grad',False),('is_leaf',True)]:check(x[k]==v,label+'.'+k)
  for k in ('storage_id','version_id','version','storage_bytes'):check(x[k]==root[k],label+'.shared-'+k)
  indices=[]
  for n in range(math.prod(shape)):
   rest=n;address=offset
   for size,stride in reversed(list(zip(shape,strides))):address+=(rest%size)*stride;rest//=size
   indices.append(address)
  expected=b''.join(original[i*width:(i+1)*width] for i in indices)
  check(len(expected)==math.prod(shape)*width,label+'.bounded-input-indices');check(x['raw_hex']==expected.hex(),label+'.raw-words')
  return x
 with ht.TensorSession(image,expected_sha256=image_pin['sha256'],trace_directory=trace) as s:
  try:
   x=own(s.from_bytes(original,spec['shape'],dtype=getattr(ht,spec['dtype'])));root=observe('root',x);audit(s)
   kind=spec['kind']
   if kind=='released_dense':
    a=own(x.transpose(0,1));alias('transpose',a,[4,3],[1,4],0);release(x);audit(s)
    b=own(a.permute(1,0));alias('permute-after-root-release',b,[3,4],[4,1],0);release(a);audit(s)
    c=own(b.as_strided((2,2),(4,1),5));alias('strided-after-root-release',c,[2,2],[4,1],5);release(b);audit(s);alias('only-final-alias-live',c,[2,2],[4,1],5)
   elif kind=='released_overlap':
    a=own(x.as_strided((2,3),(0,2),1));alias('overlap',a,[2,3],[0,2],1);release(x);audit(s)
    b=own(a.transpose(0,1));alias('transpose-overlap',b,[3,2],[2,0],1);release(a);audit(s);alias('overlap-after-parent-release',b,[3,2],[2,0],1)
   elif kind=='released_empty':
    a=own(x.as_strided((3,0,2),(1,9,3),0));alias('empty-alias',a,[3,0,2],[1,9,3],0);release(x);audit(s)
    b=own(a.permute(2,1,0));alias('empty-permute',b,[2,0,3],[3,9,1],0);release(a);audit(s);alias('empty-after-parent-release',b,[2,0,3],[3,9,1],0)
   elif kind=='released_scalar':
    a=own(x.permute(()));alias('scalar-permute',a,[],[],0);release(x);audit(s)
    b=own(a.as_strided((2,2),(0,0),0));alias('scalar-overlap',b,[2,2],[0,0],0);release(a);audit(s);alias('scalar-after-parent-release',b,[2,2],[0,0],0)
   elif kind=='same_frame':
    data=struct.pack('<10Q',2,2,3,0,0,4,1,0,0,1)
    rows=s.native.request([(111,x._handle,ht.Payload(data),80),(159,1,1,ht.reference(1),0,1),(41,ht.reference(1))])
    check(len(rows)==3 and rows[2].value==1 and not rows[2].payload,'same-frame-result-and-release')
    row['released_handles'].append(rows[0].value);b=own(s._wrap(rows[1]));alias('same-frame-second-view',b,[3,2],[1,4],1);release(x);audit(s);alias('same-frame-after-root-release',b,[3,2],[1,4],1)
   elif kind=='empty_end_offset':
    a=own(x.as_strided((0,3),(3,1),12));alias('empty-end',a,[0,3],[3,1],12);release(x);audit(s)
    b=own(a.permute(1,0));alias('empty-end-permute',b,[3,0],[1,3],12);release(a);audit(s);alias('empty-end-after-parent-release',b,[3,0],[1,3],12)
   else:
    assert kind=='preserved_rejections'
    a=own(x.transpose(0,1));first=alias('control-alias',a,[4,3],[1,4],0)
    actions={'requires_grad':lambda:a.requires_grad_(True),'reshape':lambda:a.reshape(12),'unsqueeze':lambda:a.unsqueeze(0),'old_unary':lambda:s.native.command(3,6,a._handle),'sgd':lambda:s.native.command(9,a._handle,0),'range':lambda:a.as_strided((2,3),(12,1),0),'axis':lambda:a.transpose(0,3)}
    for label,action in actions.items():
     status=0
     try:result=action()
     except ht.NativeError as e:status=e.status
     else:
      if isinstance(result,ht.Tensor) and result not in owned:own(result)
     row['refusals'].append({'name':label,'status':status,'expected':refusals[label]});check(status==refusals[label],label+'.status')
     check(observe(label+'-root-after',x)==root,label+'.root-unchanged');check(observe(label+'-alias-after',a)==first,label+'.alias-unchanged');audit(s)
    release(x);audit(s);alias('alias-survives-rejected-ad-and-root-release',a,[4,3],[1,4],0)
   for t in reversed(owned):release(t)
   audit(s)
   probe=own(s.from_bytes(struct.pack('<f',2.0),[],dtype=ht.float32));p=observe('post-release-fresh-probe',probe);check(p['raw_hex']==struct.pack('<f',2.0).hex() and p['shape']==[],'post-release-new-literal');release(probe);audit(s)
  except Exception as e:
   row.update(status='FAIL',error_type=type(e).__name__,error=str(e))
   if isinstance(e,ht.NativeError):row['native_status']=e.status
  finally:
   for t in reversed(owned):
    if not t._released:
     try:release(t)
     except Exception as e:row['cleanup_errors'].append({'type':type(e).__name__,'message':str(e)})
 T=json.loads((trace/'transport.json').read_bytes())
 check(T['exit_code']==0 and T['clean_eof'] and T['process_stopped'] and T['error'] is None and not T['cleanup_errors'],'complete-clean-termination')
 check(T['attempted_frames']==T['completed_frames'],'all-frames-completed')
 check(T['binary_before']==T['binary_after']==image_pin,'native-identity-stable')
 check((trace/'stderr.bin').read_bytes()==(trace/'stdout-after-responses.bin').read_bytes()==b'','both-streams-complete-and-empty')
 row['terminal']={'exit_code':T['exit_code'],'clean_eof':T['clean_eof'],'frames':T['completed_frames']}
 return row

def main():
 global N,REPLAY_INPUTS
 p=argparse.ArgumentParser();p.add_argument('--bindings',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--matrix',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--replay',type=Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);files=sorted(a.bindings.glob('*.py'));assert len(files)==11
 paths=files+[a.image,a.source,a.build,a.matrix,Path(__file__).resolve()];before={str(x.resolve()):identity(x) for x in paths}
 matrix=json.loads(a.matrix.read_bytes());image_pin=pin(a.image.read_bytes());REPLAY_INPUTS={}
 sys.path.insert(0,str(a.bindings.parent));ht=importlib.import_module('heptatorch');N=importlib.import_module('heptatorch._native');TM=importlib.import_module('heptatorch._tensor');assert Path(ht.__file__).resolve().parent==a.bindings.resolve()
 if a.replay:
  import subprocess
  def forbidden(*args,**kwargs):raise AssertionError('replay must not launch any process')
  subprocess.Popen=forbidden;TM.NativeSession=Replay
 started=time.monotonic();rows=[]
 for spec in matrix['cases']:
  folder=a.output/'cases'/spec['id'];folder.mkdir(parents=True)
  trace=(a.replay if a.replay else a.output)/'cases'/spec['id']/'trace'
  row=run_case(spec,ht,a.image,image_pin,trace,matrix['refusals']);save(folder/'observation.json',row);rows.append(row)
  if a.replay:
   old=a.replay/'cases'/spec['id']/'observation.json';REPLAY_INPUTS[str(old.resolve())]=identity(old);assert row==json.loads(old.read_bytes()),spec['id']
 after={str(x.resolve()):identity(x) for x in paths};assert after==before
 for path,value in REPLAY_INPUTS.items():assert identity(Path(path))==value
 report={'schema':'heptatorch.complex-same-dtype-view.lifecycle-result.v1','status':'PASS' if all(x['status']=='PASS' and not x['cleanup_errors'] for x in rows) else 'FAIL','cases':len(rows),'passed':sum(x['status']=='PASS' and not x['cleanup_errors'] for x in rows),'checks':sum(x['checks'] for x in rows),'frames':sum(x['terminal']['frames'] for x in rows),'failed_ids':[x['id'] for x in rows if x['status']!='PASS' or x['cleanup_errors']],'image':image_pin,'source':pin(a.source.read_bytes()),'matrix':pin(a.matrix.read_bytes()),'all_inputs_unchanged':True,'all_recorded_requests_and_observations_replayed':bool(a.replay),'replay_input_count':len(REPLAY_INPUTS),'native_executed':not bool(a.replay),'torch_executed':False,'elapsed_seconds':time.monotonic()-started,'cross_dtype_ad_or_successful_complex_mutation_qualified':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False}
 save(a.output/'report.json',report);save(a.output/'results.json',rows);save(a.output/'inputs-before.json',before);save(a.output/'inputs-after.json',after);save(a.output/'replay-inputs.json',REPLAY_INPUTS)
 print(json.dumps(report));assert report['status']=='PASS'
if __name__=='__main__':main()

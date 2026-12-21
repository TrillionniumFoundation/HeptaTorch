"""Ordinary own-session fill boundaries and same-frame reference/rollback controls."""
import argparse,hashlib,importlib,json,struct,sys,time
from pathlib import Path
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ['bindings','image','source','build','matrix','output']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--replay',type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 own=Path(__file__).resolve();sys.path.insert(0,str(own.parent));C=importlib.import_module('capture_native_fill_v1');R=importlib.import_module('wire_replay_v1')
 sys.path.insert(0,str(a.bindings.parent));ht=importlib.import_module('heptatorch');N=importlib.import_module('heptatorch._native');TM=importlib.import_module('heptatorch._tensor')
 assert Path(ht.__file__).resolve().parent==a.bindings.resolve()
 paths=sorted(a.bindings.glob('*.py'))+[a.image,a.source,a.build,a.matrix,own,Path(C.__file__),Path(R.__file__)];assert len(paths)==18
 before={str(p.resolve()):C.identity(p) for p in paths};C.save(a.output/'inputs-before.json',before)
 image=C.pin(a.image.read_bytes());build=json.loads(a.build.read_bytes());assert build['native_sha256']==image['sha256'] and build['source_sha256']==C.pin(a.source.read_bytes())['sha256']
 matrix=json.loads(a.matrix.read_bytes());assert matrix['schema']=='heptatorch.complex-fill.native-boundaries.v1' and len(matrix['cases'])==21
 R.N=N;R.pin=C.pin;R.identity=C.identity;R.REPLAY_INPUTS={}
 if a.replay:
  import subprocess
  def forbidden(*args,**kwargs):raise AssertionError('offline control replay cannot start a process')
  subprocess.Popen=forbidden;TM.NativeSession=R.Replay
 rows=[];started=time.monotonic()
 for spec in matrix['cases']:
  d=a.output/'cases'/spec['id'];d.mkdir(parents=True);trace=(a.replay or a.output)/'cases'/spec['id']/'trace'
  row={'id':spec['id'],'checks':0,'failures':[],'observations':[],'audits':[],'cleanup_errors':[]};owned=[]
  def check(label,actual,expected):
   row['checks']+=1
   if actual!=expected:row['failures'].append({'label':label,'actual':actual,'expected':expected})
  def observe(label,nodes):
   x=C.snapshot(nodes);row['observations'].append({'label':label,'state':x});return x
  def audit(label,session):
   value=session.audit();row['audits'].append({'label':label,'value':value});check(label,value,True)
  with ht.TensorSession(a.image,expected_sha256=image['sha256'],trace_directory=trace) as session:
   try:
    dtype=getattr(ht,spec['dtype']);kind=spec['kind']
    if kind=='same_frame':
     fmt='<ff' if dtype is ht.complex64 else '<dd';raw=struct.pack(fmt,1.0,-2.0)*3;value=struct.pack(fmt,-0.0,3.25);words=struct.unpack('<II' if dtype is ht.complex64 else '<QQ',value)
     commands=[TM._literal(raw,(3,),dtype,False,command_count=4),(3,60124,ht.reference(1),*words),(98,ht.reference(1),0,3),(41,ht.reference(1))]
     result=session.native.request(commands);check('four-results',len(result),4);check('fill-original-canonical-handle',result[1].value,result[0].value);check('fill-no-payload',result[1].payload.hex(),'');check('read-count',result[2].value,3);check('paired-words',result[2].payload.hex(),(value*3).hex());check('released-once',result[3].value,1);audit('post-same-frame',session)
    else:
     count=257 if kind=='count257' else 3
     raw=TM._pack([complex(1.25,-2.5) if dtype in (ht.complex64,ht.complex128) else 1]*count,dtype)
     x=session.from_bytes(raw,(count,),dtype=dtype,requires_grad=spec.get('requires_grad',False));owned.append(x);nodes={'root':x}
     if dtype in (ht.complex64,ht.complex128):
      y=x.as_strided((2,),(1,),1);owned.append(y);nodes['alias']=y
     initial=observe('before',nodes)
     command=(3,60124,x._handle,0,0)
     if kind=='reserved':command=tuple([3,60124,x._handle,0,0]+[int(i==spec['position']) for i in (5,6,7)])
     elif kind=='narrow_high':command=(3,60124,x._handle,1<<32 if spec['lane']=='real' else 0,1<<32 if spec['lane']=='imag' else 0)
     elif kind=='old_kind':command=(3,6,x._handle)
     elif kind=='enable_ad':command=(90,x._handle,1)
     status=0
     try:
      if kind=='rollback':
       value=TM._pack([complex(4.5,-7.25)],dtype);words=struct.unpack('<II' if dtype is ht.complex64 else '<QQ',value)
       session.native.request([(3,60124,x._handle,*words),(3,60124,x._handle,0,0,1)])
      else:session.native.request([command])
     except ht.NativeError as error:status=error.status
     row['observed_status']=status;check('precise-status',status,spec['status']);check('full-observations-unchanged',observe('after-rejection',nodes),initial);audit('after-rejection',session)
     if kind in ('rollback','enable_ad'):
      y=nodes['alias'];result=y.fill_(complex(2.0,-3.0));check('continued-fill-same-object',result is y,True)
      follow=observe('after-followup-success',nodes)
      check('shared-version-increment',follow['tensors']['root']['version'],initial['tensors']['root']['version']+1)
      check('alias-version',follow['tensors']['alias']['version'],follow['tensors']['root']['version']);audit('after-followup-success',session)
    probe=session.from_bytes(struct.pack('<f',2.0),(),dtype=ht.float32);owned.append(probe);check('session-probe',probe.item(),2.0);probe.release();audit('after-probe',session)
   except Exception as error:
    row['failures'].append({'label':'unexpected-exception','type':type(error).__name__,'message':str(error)})
   finally:
    for t in reversed(owned):
     if not t._released:
      try:t.release()
      except Exception as error:row['cleanup_errors'].append({'type':type(error).__name__,'message':str(error)})
    audit('after-release-all',session)
  terminal=json.loads((trace/'transport.json').read_bytes());check('exit',terminal['exit_code'],0);check('clean-eof',terminal['clean_eof'],True);check('frames-complete',terminal['attempted_frames'],terminal['completed_frames']);check('binary-stable-before',terminal['binary_before'],image);check('binary-stable-after',terminal['binary_after'],image);check('process-stopped',terminal['process_stopped'],True);check('transport-error',terminal['error'],None);check('cleanup-errors',terminal['cleanup_errors'],[]);check('stderr',(trace/'stderr.bin').read_bytes().hex(),'');check('extra-stdout',(trace/'stdout-after-responses.bin').read_bytes().hex(),'')
  row['frames']=terminal['completed_frames'];row['status']='PASS' if not row['failures'] and not row['cleanup_errors'] else 'FAIL';C.save(d/'observation.json',row);rows.append(row)
  if a.replay:
   old=a.replay/'cases'/spec['id']/'observation.json';R.REPLAY_INPUTS[str(old.resolve())]=C.identity(old);assert row==json.loads(old.read_bytes()),spec['id']
 after={str(p.resolve()):C.identity(p) for p in paths};assert before==after;C.save(a.output/'inputs-after.json',after)
 for path,value in R.REPLAY_INPUTS.items():assert C.identity(Path(path))==value
 C.save(a.output/'replay-inputs.json',R.REPLAY_INPUTS)
 report={'status':'PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL','cases':len(rows),'passed':sum(x['status']=='PASS' for x in rows),'failed_ids':[x['id'] for x in rows if x['status']!='PASS'],'checks':sum(x['checks'] for x in rows),'frames':sum(x['frames'] for x in rows),'image':image,'source':C.pin(a.source.read_bytes()),'matrix':C.pin(a.matrix.read_bytes()),'all_inputs_unchanged':True,'native_executed':not bool(a.replay),'all_frames_and_observations_replayed':bool(a.replay),'torch_executed':False,'source33_qualified':False,'default_changed':False,'elapsed_seconds':time.monotonic()-started}
 C.save(a.output/'report.json',report);C.save(a.output/'results.json',rows);print(json.dumps(report,sort_keys=True));assert report['status']=='PASS'
if __name__=='__main__':main()

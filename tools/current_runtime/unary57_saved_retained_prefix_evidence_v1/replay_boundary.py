"""Replay frozen boundary observers against archived frames and complete owner bytes."""
import argparse,gzip,hashlib,importlib.util,json,struct,sys
from pathlib import Path
if sys.flags.optimize:raise SystemExit('Assertions must remain enabled; do not use -O.')
OLD=Path('/var/tmp/HeptaTorch-unary57-retained-error-prefix-v2')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def clean(v):
 if isinstance(v,dict):return{k:clean(x)for k,x in v.items()if k!='traceback'}
 if isinstance(v,list):return[clean(x)for x in v]
 return v
def module(path,name):
 for k in list(sys.modules):
  if k=='heptatorch'or k.startswith('heptatorch.')or k in('record_tools','owner_client'):sys.modules.pop(k)
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def replay(R,runner,actual):
 m=module(runner,'frozen_boundary_observer');report=json.loads((actual/'report.json').read_bytes());matrix=json.loads((runner.parent/'matrix.json').read_bytes())
 assert report['status']=='PASS'and report['total']==report['passed']==36 and len(matrix['cases'])==36
 profile=report['profile'];native_pin=next(v for v in report['inputs_before'].values()if v['sha256']==profile['image']['sha256'])
 assert report['inputs_before']==report['inputs_after']
 transport=m.ht._tensor;old=transport.NativeSession;capture=getattr(m,'capture_owner',None);results=[]
 try:
  for case,stored in zip(matrix['cases'],report['cases'],strict=True):
   assert case==stored['case']and case['name']==stored['name'];directory=actual/case['name'];checked=m.R.verify_transport(directory,native_pin)
   frames=[json.loads(x)for x in(directory/'frames.jsonl').read_text().splitlines()]
   req=(directory/'requests.frames.bin').open('rb');res=(directory/'responses.frames.bin').open('rb')
   state=dict(next=0,closed=False,owners=0);normalized=[]
   class Replay:
    def __init__(self,*args,**kwargs):pass
    @property
    def closed(self):return state['closed']
    def __enter__(self):return self
    def __exit__(self,*args):self.close();return False
    def close(self):
     assert state['next']==len(frames)and not req.read(1)and not res.read(1);state['closed']=True
    def command(self,opcode,*fields):return self.request([(opcode,*fields)])[0]
    def request(self,commands):
     commands=list(commands);return self.exchange(m.api.encode_packet(commands),expected_opcodes=tuple(x[0]for x in commands))
    def exchange(self,packet,*,expected_opcodes=None):
     assert state['next']<len(frames);event=frames[state['next']];assert event['frame']==state['next']+1
     a=req.read(event['request']['bytes']);b=res.read(event['response']['bytes'])
     assert a==b'HTOWNR01'+struct.pack('<Q',len(packet))+packet and sha(a)==event['request']['sha256']
     assert sha(b)==event['response']['sha256']and b[:8]==b'HTOWNS01'and struct.unpack_from('<Q',b,8)[0]+16==len(b)
     state['next']+=1
     try:rows=m.api._parse_response(b[16:])
     except m.api.NativeError as e:
      assert e.status==event['status']and len(b)==48
      magic,version,count,status=struct.unpack_from('<8s3Q',b,16);assert magic==b'HTORSP03'and version==3 and count==0 and status==e.status
      normalized.append(dict(frame=event['frame'],status=e.status,bytes=b.hex()));raise
     assert event['status']==0
     if expected_opcodes is not None:assert tuple(x.opcode for x in rows)==tuple(expected_opcodes)
     return rows
   transport.NativeSession=Replay
   def recorded_capture(session,root,label):
    index=state['owners']//2;which='before'if state['owners']%2==0 else'after';assert label==which+'-'+str(index+1)
    boundary=stored['owner_boundaries'][index];row=boundary[which];path=R/Path(row['archive']).relative_to(OLD)
    packed=path.read_bytes();assert len(packed)==row['archive_bytes']and sha(packed)==row['archive_sha256']
    raw=gzip.decompress(packed);assert len(raw)==row.get('raw_bytes',row.get('bytes'))and sha(raw)==row.get('raw_sha256',row.get('sha256'))
    state['owners']+=1
    class RecordedMapping:
     def mapped(self,pointer):
      values=[]
      if pointer==boundary['before']['pointer']:values.append(boundary['old_pointer_mapped'])
      if pointer==boundary['after']['pointer']:values.append(boundary['new_pointer_mapped'])
      assert values and all(x==values[0]for x in values);return values[0]
    return dict(row),raw,RecordedMapping()
   if capture is not None:m.capture_owner=recorded_capture
   row=dict(name=case['name'],case=case,status='FAIL',checks=[],observations=[],stage='start')
   if 'owner_root'in stored:row['owner_root']=stored['owner_root']
   with m.ht.TensorSession('recorded-only',expected_sha256=profile['image']['sha256'])as session:
    try:m.run_case(session,case,row,profile['variant'])
    except BaseException as e:row['error']=m.error(e)
    try:row['final_audit']=session.audit()
    except BaseException as e:row['audit_error']=m.error(e)
   req.close();res.close();assert state['closed']and state['next']==checked['frames']
   if capture is not None:assert state['owners']==2*len(stored['owner_boundaries'])
   row['normalized_errors']=normalized
   ok=all(x['passed']for x in row['checks'])and row.get('stage')=='complete'and row.get('final_audit')is True and not any(k.endswith('_error')or k=='error'for k in row)
   row['status']='PASS'if ok else'FAIL';expected={k:v for k,v in stored.items()if k!='transport'}
   assert clean(row)==clean(expected),(case['name'],[k for k in set(row)|set(expected)if clean(row.get(k))!=clean(expected.get(k))])
   assert row['status']=='PASS'
   results.append(dict(name=case['name'],frames=state['next'],checks=len(row['checks']),complete_observer_record_equal=True,owner_captures=state['owners'],request_bytes_equal=True,original_response_parser_used=True,recorded_mapping_observations_only=capture is not None))
 finally:
  transport.NativeSession=old
  if capture is not None:m.capture_owner=capture
 return dict(runner=str(runner.relative_to(R)),actual=str(actual.relative_to(R)),status='PASS',cases=36,frames=sum(x['frames']for x in results),checks=sum(x['checks']for x in results),records=results,native_executed=False,live_mapping_reobserved=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--originals',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();R=a.originals.resolve();a.output.mkdir(parents=True,exist_ok=False)
 jobs=[]
 for group in('boundary36-v2','boundary36-owner-v2'):
  for variant in('baseline','candidate'):jobs.append((R/group/'run.py',R/group/(variant+'-actual')))
 for fault in('seed','retain','cleanup'):jobs.append((R/'failure-prefix-diagnostics-v1/observer/run.py',R/'failure-prefix-diagnostics-v1'/fault/'actual36'))
 jobs.append((R/'failure-prefix-sticky6-diagnostic-v1/observer/run.py',R/'failure-prefix-sticky6-diagnostic-v1/sticky6/actual36'))
 rows=[]
 for i,(runner,actual)in enumerate(jobs):
  result=replay(R,runner,actual);(a.output/('stage-%02d.json'%i)).write_bytes(enc(result));rows.append(result)
 result=dict(status='PASS_COMPLETE_FROZEN_BOUNDARY_REPLAY',stages=8,cases=288,frames=sum(x['frames']for x in rows),checks=sum(x['checks']for x in rows),owner_captures=sum(y['owner_captures']for x in rows for y in x['records']),native_executed=False,original_pointer_observations_reobserved=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False)
 (a.output/'report.json').write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()

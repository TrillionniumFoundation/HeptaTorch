"""Pure read-only proof of the modern constructor's two actual configuration frames."""
import argparse,hashlib,json,os,stat,struct
from pathlib import Path
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==raw
def verify(current,basis,output):
 current=Path(current);basis=Path(basis);output=Path(output);output.mkdir(parents=True,exist_ok=False);seen={}
 def read(path):
  path=Path(path);s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  physical={k:getattr(s,k)for k in FIELDS};raw=path.read_bytes();assert physical=={k:getattr(path.lstat(),k)for k in FIELDS}
  row={**pin(raw),'physical':physical};assert str(path)not in seen or seen[str(path)]==row
  seen[str(path)]=row;return raw
 def framed(raw,magic):
  offset=0;out=[]
  while offset<len(raw):
   assert len(raw)-offset>=16
   m,size=struct.unpack_from('<8sQ',raw,offset);assert m==magic and size>=32
   frame=raw[offset:offset+16+size];assert len(frame)==16+size
   out.append(frame);offset+=len(frame)
  assert offset==len(raw)
  return out
 def request_commands(frame):
  magic,count,extent,version=struct.unpack_from('<8sQQQ',frame,16)
  assert magic==b'HTORCH03'and extent==len(frame)-16 and extent>=32+64*count
  return [struct.unpack_from('<8Q',frame,48+64*i)for i in range(count)]
 def load(root,label):
  t=root/'traces'/label
  requests=framed(read(t/'requests.frames.bin'),b'HTOWNR01')
  responses=framed(read(t/'responses.frames.bin'),b'HTOWNS01')
  rows=[json.loads(line)for line in read(t/'frames.jsonl').splitlines()]
  transport=json.loads(read(t/'transport.json'))
  assert len(requests)==len(responses)==len(rows)==transport['completed_frames']==transport['attempted_frames']
  assert transport['exit_code']==0 and transport['clean_eof']and transport['process_stopped']
  assert not transport['cleanup_errors']and transport['error']is None and transport['automatic_request_retry']is False
  assert read(t/'stderr.bin')==read(t/'stdout-after-responses.bin')==b''
  assert transport['stderr']['bytes']==transport['stdout_after_responses']['bytes']==0
  assert transport['requests.frames.bin']==pin(b''.join(requests))
  assert transport['responses.frames.bin']==pin(b''.join(responses))
  assert transport['frames.jsonl']==pin(read(t/'frames.jsonl')) and transport['binary_before']==transport['binary_after']
  for i,(q,a,row)in enumerate(zip(requests,responses,rows),1):
   assert row['frame']==i and row['request']==pin(q)and row['response']==pin(a)and row['status']==0
   assert struct.unpack_from('<8sQQQ',a,16)[:2]==(b'HTORSP03',3)
   assert struct.unpack_from('<8sQQQ',a,16)[3]==0
   request_commands(q)
  return requests,responses,rows,transport
 expected_command=(60082,0,1,0,0,0,0,0)
 expected_request=b'HTOWNR01'+struct.pack('<Q',96)+b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',*expected_command)
 expected_response=b'HTOWNS01'+struct.pack('<Q',64)+b'HTORSP03'+struct.pack('<3Q',3,1,0)+struct.pack('<4Q',60082,0,2,0)
 read(Path(__file__))
 out=[]
 for label,original_count in [('left',20),('right',19)]:
  oq,oa,ol,ot=load(basis,label);nq,na,nl,nt=load(current,label)
  assert len(oq)==original_count and len(nq)==original_count+1
  assert nq[0]==expected_request and na[0]==expected_response
  assert nq[1:]==oq and na[1:]==oa
  assert [{k:v for k,v in x.items()if k!='frame'}for x in nl[1:]]==[{k:v for k,v in x.items()if k!='frame'}for x in ol]
  commands=[(i,c)for i,q in enumerate(nq)for c in request_commands(q)if c[0]in(60082,60083)]
  assert commands==[(0,expected_command)]
  assert not any(c[0]in(60082,60083)for q in oq for c in request_commands(q))
  out.append({'session':label,'basis_frames':len(oq),'current_frames':len(nq),'added_frames':1,'request':pin(nq[0]),'response':pin(na[0]),'actual_command':list(expected_command),'actual_response':[60082,0,2,0],'remaining_request_frames_byte_identical':True,'remaining_response_frames_byte_identical':True,'remaining_frame_log_rows_equal_except_sequence_number':True,'basis_image':ot['binary_before'],'current_image':nt['binary_before']})
 old_observation=json.loads(read(basis/'observation.json'));new_observation=json.loads(read(current/'observation.json'))
 assert old_observation['semantic']==new_observation['semantic']
 old_report=json.loads(read(basis/'report.json'));new_report=json.loads(read(current/'report.json'))
 assert old_report['frames']==39 and new_report['frames']==41
 for r in [old_report,new_report]:
  assert r['status']=='PASS_CROSS_SESSION_BOUNDARY'and r['sessions']==2 and r['cases']==1 and r['no_copy_command_sent']and r['native_executed']and not r['Torch_executed']
 before=dict(seen);put(output/'inputs-before.json',enc(before))
 for path in list(seen):read(Path(path))
 assert seen==before;put(output/'inputs-after.json',enc(seen))
 result={'schema':'heptatorch.mode-constructor-transport-proof.v1','status':'PASS_TWO_REAL_MODE_FRAMES','basis':str(basis),'current':str(current),'basis_frames':39,'current_frames':41,'added_configuration_frames':2,'semantic_equal':True,'remaining_request_and_response_bytes_equal':True,'sessions':out,'inputs':len(seen),'inputs_bytes_and_physical9_unchanged':True,'native_executed':False,'Torch_executed':False,'compiler_executed':False,'numeric_policy_changed':False}
 put(output/'report.json',enc(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--current',required=True);p.add_argument('--basis',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 print(json.dumps(verify(a.current,a.basis,a.output),sort_keys=True))

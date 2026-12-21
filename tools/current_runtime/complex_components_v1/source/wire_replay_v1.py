import json,struct
from pathlib import Path
N = None
REPLAY_INPUTS = {}
pin = None
identity = None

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


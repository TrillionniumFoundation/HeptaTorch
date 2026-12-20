#!/usr/bin/env python3
"""Pure replay of every complete public request/response using the frozen observer."""
import json,struct
from pathlib import Path
def replay_case(observer,binary,folder,spec,original,read):
 N=observer.N;W=N.W;folder=Path(folder)
 requests=read(folder/'requests.frames.bin');responses=read(folder/'responses.frames.bin')
 terminal=json.loads(read(folder/'transport.json'));frames=json.loads(read(folder/'frames.json'))
 W.need(terminal==original['transport'],'whole original terminal')
 W.need(terminal['exit_code']==0 and terminal['stdin_closed_normally'] and terminal['stdout_EOF']and terminal['stderr_EOF'],'normal complete terminal')
 error=read(folder/'stderr.bin');extra=read(folder/'stdout-after-eof.bin')
 W.need(not error and not extra and terminal['stderr']==W.pin(error)and terminal['stdout_after_final_response']==W.pin(extra),'both whole empty terminal streams and exact pins')
 W.need(terminal['only_public_protocol_used']is True and terminal['process_memory_accessed']is False,'original ordinary public protocol scope')
 W.need(terminal['requests']==W.pin(requests)and terminal['responses']==W.pin(responses),'all original raw-frame bytes')
 def split(raw,magic):
  rows=[];at=0
  while at<len(raw):
   W.need(at+16<=len(raw),'complete raw frame header')
   actual,n=struct.unpack_from('<8sQ',raw,at);W.need(actual==magic and 32<=n<=W.MIB and at+16+n<=len(raw),'whole bounded raw frame')
   rows.append(raw[at:at+16+n]);at+=16+n
  W.need(at==len(raw),'all frame bytes consumed');return rows
 rq=split(requests,b'HTOWNR01');rp=split(responses,b'HTOWNS01')
 W.need(len(rq)==len(rp)==len(frames)==terminal['frames']==original['frames'],'every original frame')
 class Session(N.Session):
  def __init__(self,unused_binary,out):
   W.need(Path(out)==folder,'exact replay output identity')
   self.out=folder;self.rows=[];self.identities={};self.snapshots=0;self.finished=False;self.at=0
  def issue(self,body,opcodes):
   W.need(self.at<len(rq),'no extra replay request')
   request=b'HTOWNR01'+struct.pack('<Q',len(body))+body
   W.need(request==rq[self.at],'each requested frame wholly equals actual original')
   response=rp[self.at];raw=response[16:];record=dict(frame=self.at+1,pid=terminal['pid'],opcodes=opcodes,request=W.pin(request),response=W.pin(response))
   self.at+=1
   try:result=W.parse(raw)
   except ValueError:
    decoded=N.decode_response(raw)
    W.need(decoded['status']or any(r['error']for r in decoded['rows']),'actual refusal only')
    record['decoded_refusal']=decoded;self.rows.append(record);raise N.Refusal(record)
   W.need([x['opcode']for x in result]==opcodes,'all original response opcodes')
   self.rows.append(record);return result
  def finish(self):
   W.need(not self.finished and self.at==len(rq),'one complete replay')
   W.need(self.rows==frames,'complete actual frame ledger exactly regenerated')
   self.finished=True;return terminal
 captured=[]
 def capture(path,value):
  W.need(Path(path)==folder/'result.json','only expected observer result');captured.append(value)
 old_session=N.Session;old_save=W.save
 try:
  N.Session=Session;W.save=capture;replayed=observer.execute(binary,folder,spec)
 finally:N.Session=old_session;W.save=old_save
 W.need(len(captured)==1 and captured[0]==replayed,'one complete replayed observer result')
 # Python traceback locations describe the replay execution itself. Preserve both,
 # and require all semantic error fields and every other complete result byte equal.
 original_copy=json.loads(json.dumps(original));replay_copy=json.loads(json.dumps(replayed));traces={}
 for label,value in(('original',original_copy),('replayed',replay_copy)):
  error=value.get('error')
  if isinstance(error,dict)and 'traceback'in error:
   W.need(error.get('type')not in(None,'Refusal')and type(error['traceback'])is str,'only actual Python error trace')
   traces[label]=error.pop('traceback')
 W.need(set(traces)in(set(),{'original','replayed'}),'both Python trace fields present')
 W.need(original_copy==replay_copy,'all replayed fields, errors, counters, lifecycle and public frames exactly match')
 return dict(index=spec['index'],frames=len(frames),snapshots=replayed['snapshots'],requests=W.pin(requests),responses=W.pin(responses),original_result=W.pin(read(folder/'result.json')),Python_execution_traces=traces,complete_result_equal_except_explicit_Python_execution_trace=True)

"""Whole pinned local source bytes and stored genuine H records, never fake IO."""
import hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
BASE=W.parent
U=BASE/'numeric-recovery-v2/unified-acceptance-next-v1'
CURRENT=BASE/'precision-logical-not-v1/inputs/current110'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def recover():
 packet=json.loads((U/'original/UNIFIED_MATERIALIZER_PACKET.json').read_bytes());inverse=json.loads(packet['patch_inverse_utf8'])
 class WholeMember:
  def __init__(self,name):self.name=name
  def read_bytes(self):
   b=(CURRENT/self.name).read_bytes()
   if self.name=='client14/heptatorch/_tensor.py':
    assert pin(b)==inverse['candidate']and b==inverse['candidate_utf8'].encode();b=inverse['original_utf8'].encode();assert pin(b)==inverse['original']
   return b
 class NumericRoot:
  def __truediv__(self,name):return WholeMember(name)
 parent=runpy.run_path(str(U/'LOCAL_SOURCE_FIXTURE.py'))['recover'];parent.__globals__['NUMERIC']=NumericRoot()
 X=parent();add,read=X['add'],X['read'];oldq=json.loads((U/'prepared/REQUEST.ready.json').read_bytes());oldroot=str(Path(oldq['controller']['path']).parent)
 for p in sorted((U/'prepared').rglob('*')):
  if p.is_file():b=p.read_bytes();add(dict(path=oldroot+'/'+p.relative_to(U/'prepared').as_posix(),**pin(b)),b)
 installed=W/'original/logical-not-installed';q=json.loads((installed/'REQUEST.ready.json').read_bytes());root=str(Path(q['controller']['path']).parent)
 for p in sorted(installed.rglob('*')):
  if p.is_file():b=p.read_bytes();add(dict(path=root+'/'+p.relative_to(installed).as_posix(),**pin(b)),b)
 D=runpy.run_path(str(installed/'MATERIALIZE_LOGICAL_NOT_SOURCE110.py'));packet_raw=(installed/'LOGICAL_NOT_MATERIALIZER_PACKET.json').read_bytes()
 files,proof=D['derive'](read,D['parse'](packet_raw));source=D['FROZEN']['output']
 assert len(files)==121 and all(pin(b)==D['EXPECTED_OUTPUTS'][n]for n,b in files.items())
 for n,b in files.items():add(dict(path=source+'/'+n,**pin(b)),b)
 actual=(BASE/'precision-copy112-source110-v1/inputs/LOGICAL_NOT_REPORT.actual.json').read_bytes();handoff=(W/'original/LOGICAL_NOT_SOURCE_HANDOFF.actual.json').read_bytes()
 add(q['source_preparation_report'],actual);add(q['source_preparation_handoff'],handoff);add(dict(path=source+'/REQUEST.original.json',**pin(packet_raw)),packet_raw)
 ready=W/'ready';current_q=json.loads((ready/'REQUEST.ready.json').read_bytes());root=str(Path(current_q['controller']['path']).parent)
 for p in sorted(ready.rglob('*')):
  if p.is_file():b=p.read_bytes();add(dict(path=root+'/'+p.relative_to(ready).as_posix(),**pin(b)),b)
 D=runpy.run_path(str(ready/'MATERIALIZE_COPY112_SOURCE110.py'));packet_raw=(ready/'COPY112_MATERIALIZER_PACKET.json').read_bytes()
 files,proof=D['derive'](read,D['parse'](packet_raw));source=D['FROZEN']['output']
 assert len(files)==121 and all(pin(b)==D['EXPECTED_OUTPUTS'][n]for n,b in files.items())
 for n,b in files.items():add(dict(path=source+'/'+n,**pin(b)),b)
 for key,name in [('source_preparation_report','REPORT.json'),('source_preparation_handoff','HANDOFF.json')]:add(current_q[key],(W/'actual-source'/name).read_bytes())
 add(dict(path=source+'/REQUEST.original.json',**pin(packet_raw)),packet_raw)
 X.update(copy112_files=files,copy112_proof=proof,current_request=current_q)
 return X

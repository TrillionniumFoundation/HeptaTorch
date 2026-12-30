"""Recover exact whole inputs locally; do not claim physical H observations."""
import hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent;U=W.parent/'unified-acceptance-next-v1';S=W.parent/'logical-not-source110-v1'
CURRENT=Path('/workspace/scratch/d5c0a953b5f8/precision-logical-not-v1/inputs/current110')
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
 class WholeNumericRoot:
  def __truediv__(self,name):return WholeMember(name)
 parent=runpy.run_path(str(U/'LOCAL_SOURCE_FIXTURE.py'))['recover'];parent.__globals__['NUMERIC']=WholeNumericRoot()
 X=parent();add=X['add'];read=X['read']
 oldq=json.loads((U/'prepared/REQUEST.ready.json').read_bytes());oldroot=str(Path(oldq['controller']['path']).parent)
 for f in sorted((U/'prepared').rglob('*')):
  if f.is_file():
   b=f.read_bytes();add(dict(path=oldroot+'/'+f.relative_to(U/'prepared').as_posix(),**pin(b)),b)
 D=runpy.run_path(str(S/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py'));packet_raw=(S/'prepared/PACKET.json').read_bytes()
 files,proof=D['derive'](read,D['parse'](packet_raw));root=D['FROZEN']['output']
 assert len(files)==121 and all(pin(b)==D['EXPECTED_OUTPUTS'][n]for n,b in files.items())
 for n,b in files.items():add(dict(path=root+'/'+n,**pin(b)),b)
 for name,local in [('REPORT.json','SOURCE_REPORT.actual.json'),('HANDOFF.json','SOURCE_HANDOFF.actual.json')]:
  b=(W/'original'/local).read_bytes();add(dict(path=root+'/'+name,**pin(b)),b)
 add(dict(path=root+'/REQUEST.original.json',**pin(packet_raw)),packet_raw)
 q=json.loads((W/'prepared/REQUEST.ready.json').read_bytes());controls=str(Path(q['controller']['path']).parent)
 for f in sorted((W/'prepared').rglob('*')):
  if f.is_file():
   b=f.read_bytes();add(dict(path=controls+'/'+f.relative_to(W/'prepared').as_posix(),**pin(b)),b)
 X.update(logical_not_files=files,logical_not_proof=proof)
 return X

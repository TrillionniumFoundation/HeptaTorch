"""Add the exact fifth source to the original four-source local fixture."""
import hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
P=W.parents[1]/'precision-copy112-supervised65-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def recover():
 X=runpy.run_path(str(P/'LOCAL_FOUR_SOURCE_FIXTURE.py'))['recover']()
 add,read=X['add'],X['read'];ready=W/'ready'
 q=json.loads((ready/'REQUEST.ready.json').read_bytes());root=str(Path(q['controller']['path']).parent)
 for p in sorted(ready.rglob('*')):
  if p.is_file():
   b=p.read_bytes();add(dict(path=root+'/'+p.relative_to(ready).as_posix(),**pin(b)),b)
 D=runpy.run_path(str(ready/'MATERIALIZE_COMPLEX_COPY_SOURCE110.py'))
 packet=(ready/'COMPLEX_COPY_MATERIALIZER_PACKET.json').read_bytes()
 files,proof=D['derive'](read,D['parse'](packet));source=D['FROZEN']['output']
 assert len(files)==121 and all(pin(b)==D['EXPECTED_OUTPUTS'][n]for n,b in files.items())
 for n,b in files.items():add(dict(path=source+'/'+n,**pin(b)),b)
 for key,name in [('source_preparation_report','REPORT.json'),('source_preparation_handoff','HANDOFF.json')]:add(q[key],(W/'actual-source'/name).read_bytes())
 add(dict(path=source+'/REQUEST.original.json',**pin(packet)),packet)
 X.update(complex_copy_files=files,complex_copy_proof=proof,current_request=q)
 return X

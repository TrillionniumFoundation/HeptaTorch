"""Derive independent physical-cursor formal controls from the complete compact endpoint."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='current110_capacity_souget_compact_zero'
NEW='current110_capacity_souget_physical_cursor'
WORK='/dev/shm/heptatorch-physical-cursor-formal-v1'
SOURCE=WORK+'/root-fixed-inputs/source/package'
CONTROL='/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2'
PREVIOUS=Path('/workspace/heptatorch-capacity-souget-compact-zero-formal-v1/DELIVERY_LEDGER.json')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(name,dest,transform):
 ledger_raw=PREVIOUS.read_bytes();need(pin(ledger_raw)==dict(bytes=51543,sha256='92b6cc43985c1e4677eb129be55d13e48afd0c497b6f8f1d3ce9a31c3f50adb4')and gitsha(ledger_raw)=='fbb78556fee8fb6fa46669f2c3b70e8b2b88f8ea','whole published compact formal ledger')
 rows=json.loads(ledger_raw)['files'];matches=[x for x in rows if x['name'].endswith('/'+name)];need(len(matches)==1,'one full fixed predecessor');r=matches[0]
 before=(ROOT/'predecessor-controls'/name).read_bytes();need(pin(before)=={k:r[k]for k in('bytes','sha256')}and gitsha(before)==r['git_blob_sha'],'complete published predecessor '+name)
 s=before.decode();steps=[]
 def edit(a,b,count=1):
  nonlocal s
  need(s.count(a)==count and count>0,'exact derivation site '+name+': '+a[:120])
  for _ in range(count):
   prior=s;at=s.index(a);s=s[:at]+b+s[at+len(a):];need(s[:at]+a+s[at+len(b):]==prior,'entire immediate inverse');steps.append(dict(offset=len(prior[:at].encode()),before=pin(prior.encode()),after=pin(s.encode()),before_utf8=a,after_utf8=b))
 def all_exact(a,b):
  if a in s:edit(a,b,s.count(a))
 transform(edit,all_exact,lambda:s)
 after=s.encode();ast.parse(after);compile(after,dest,'exec');value=after
 for row in reversed(steps):
  a,b=row['before_utf8'].encode(),row['after_utf8'].encode();at=row['offset'];need(pin(value)==row['after']and value[at:at+len(b)]==b,'whole reverse input');value=value[:at]+a+value[at+len(b):];need(pin(value)==row['before'],'whole reverse output')
 need(value==before,'complete published predecessor restored')
 with (ROOT/dest).open('xb')as f:f.write(after)
 proof=dict(schema='heptatorch.physical-cursor.formal-controller-full-derivation.v1',published_predecessor_ledger=pin(ledger_raw),published_predecessor_git_blob=r['git_blob_sha'],before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=s),steps=steps)
 with (ROOT/('COMPLETE_'+dest.replace('.','_')+'_DERIVATION.json')).open('xb')as f:f.write(enc(proof))
 return dict(name=dest,**pin(after),git_blob_sha=gitsha(after),whole_inverse=True,steps=len(steps))
def shared(edit,all_exact,get):
 all_exact(OLD,NEW)
 all_exact('/tmp/heptatorch-capacity-souget-compact-zero-formal-v1',WORK)
 all_exact('capacity-souget-compact-zero','capacity-souget-physical-cursor')
 all_exact('heptatorch.compact-zero.','heptatorch.physical-cursor.')
 all_exact('44442','44444');all_exact('210380','210388')
 all_exact("dict(bytes=25880,sha256='1feeb8993cebc2bef0603185d6b9ed93085c4f3320ab0dcb958a4955291bffee')","dict(bytes=25886,sha256='3af3ba7a0103b74dba3efdab9e8b9fc7f9c581f4f4ed6944aba8246df8b45da8')")
 all_exact("dict(bytes=6510,sha256='1361659cbf3b600921ced4abc9f31cbf2ebe5aab54b84c911cfce49a5cad37d9')","dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1')")
def prep(edit,all_exact,get):
 shared(edit,all_exact,get)
 edit("root_package=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cursor-v2/source/package')","root_package=Path("+repr(SOURCE)+")")
 edit("root_control=Path('/workspace/heptatorch-root-capacity-souget-physical-cursor-v2')","root_control=Path("+repr(CONTROL)+")")
 edit("root_control/'MODEL_CANONICAL_FUNCTION_INVERSE.json'","root_control/'CANONICAL_FUNCTION_INVERSE.json'")
 edit("dict(bytes=19235,sha256='988d80a4647d50fc2c62bf940c2b19a9c119d1ccc5fe2abb29220ca4f5be6004')","dict(bytes=27370,sha256='657ddd72f48646709869cf246eb2320dae09d5831a149301663ab4dc2b47a5e8')")
 edit("wf['name']='Isolated Owner-v9 capacity so_uget compact ordered-zero full65 machine64 original3043'","wf['name']='Isolated Owner-v9 capacity so_uget physical cursor full65 machine64 original3043'")
 all_exact('whole frozen ordered-zero function relation','whole frozen physical-cursor function relation')
def bridge(edit,all_exact,get):
 shared(edit,all_exact,get)
 edit('ROOT=Path('+repr(WORK)+')','ROOT=Path(__file__).resolve().parent')
def binding(edit,all_exact,get):
 shared(edit,all_exact,get)
 edit("SOURCE=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cursor-v2/source/package')","SOURCE=Path("+repr(SOURCE)+")\nRECORDED_SOURCE=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/source/package')\nNATIVE_ROOT=Path("+repr(WORK+'/root-fixed-inputs/native')+")")
 edit("CONTROL=Path('/workspace/heptatorch-root-capacity-souget-physical-cursor-v2')","CONTROL=Path("+repr(CONTROL)+")")
 edit("CONTROL/'NATIVE_BUILD_V3_REPORT.json'","CONTROL/'NATIVE_BUILD_REPORT.json'")
 edit("dict(bytes=428936,sha256='96f8ec6169670a912591a8d2e89dae2e2d91a11ca8d42f4ecf6e088e2a6bcb5a')","dict(bytes=430999,sha256='1ac388f3659c84c1e4cb4b3fdcac0419485da640fdfffca22920f62e8aeb30df')")
 edit("row=watched[str(SOURCE/n)]","row=watched[str(RECORDED_SOURCE/n)]")
 edit(" for x in r['complete64_objects']:\n  assert x['source']", " for x in r['complete64_objects']:\n  assert pin((NATIVE_ROOT/'objects'/(x['name']+'.o')).read_bytes())==x['object']\n  assert x['source']")
 edit(" native=Path(r['native']['path']).read_bytes();np=pin(native)"," native=(NATIVE_ROOT/'heptatorch').read_bytes();np=pin(native)\n assert pin((NATIVE_ROOT/'linker.input').read_bytes())==r['processes'][1]['input'] and (NATIVE_ROOT/'linker.stdout').read_bytes()==native")
 edit("dict(bytes=16773120,sha256='f8098b82879f2259edb98a256c5ba598a12a5d63d93fa8ca2e66b697290babcd')","dict(bytes=16777216,sha256='8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241')")
 edit("len(native)+4096==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==4096","len(native)==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==0")
 edit('native=np,image_headroom_bytes=4096',"native=np,image_headroom_bytes=0,complete64_actual_object_bytes_read=True,complete_link_input_read=True,recorded_native_path=r['native']['path'],restored_native_path=str(NATIVE_ROOT/'heptatorch'),original_temporary_entity_continuity_claimed=False")
def main():
 files=[derive('PREPARE_FORMAL_COMPACT_ZERO.py','PREPARE_FORMAL_PHYSICAL_CURSOR.py',prep),derive('CHECK_FORMAL_COMPACT_ZERO.template.py','CHECK_FORMAL_PHYSICAL_CURSOR.template.py',shared),derive('FINALIZE_FORMAL_COMPACT_ZERO.py','FINALIZE_FORMAL_PHYSICAL_CURSOR.py',shared),derive('RUN_LOCAL_BRIDGE_CHECKS.py','RUN_LOCAL_BRIDGE_CHECKS.py',bridge),derive('BIND_EXISTING_ROOT_DIAGNOSTIC.py','BIND_EXISTING_ROOT_DIAGNOSTIC.py',binding)]
 print(json.dumps(dict(status='DERIVED_COMPLETE_PHYSICAL_FORMAL_CONTROLLERS',files=files),sort_keys=True))
if __name__=='__main__':main()

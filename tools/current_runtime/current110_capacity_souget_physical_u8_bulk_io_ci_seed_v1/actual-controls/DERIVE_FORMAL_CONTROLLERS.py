"""Derive isolated bulk-I/O formal controls with complete checked inverses."""
import ast,hashlib,json,re
from pathlib import Path
P=Path('/workspace/heptatorch-physical-cursor-formal-v1')
W=Path('/workspace/heptatorch-physical-cursor-u8-bulk-formal-v1')
B=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1')
C=Path('/workspace/heptatorch-physical-cursor-u8-bulk-io-v1')
S=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/source-v5/package')
OLDROOT=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete written control '+str(p))
def functions(b):return {m[1]:m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',b,re.M)}
def main():
 W.mkdir(exist_ok=True);B.mkdir(exist_ok=True)
 old_view=(OLDROOT/'CANONICAL_FUNCTION_INVERSE.json').read_bytes()
 need(pin(old_view)==dict(bytes=27370,sha256='657ddd72f48646709869cf246eb2320dae09d5831a149301663ab4dc2b47a5e8'),'complete published parent canonical relation')
 v=json.loads(old_view);before=v['before']['whole_utf8'].encode()
 core=(S/'source82/tools/current_runtime/source/runtime.hepta').read_bytes();after=functions(core)[b'to_view_sync_requires']
 need(pin(before)==dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c'),'whole canonical view')
 need(pin(after)==dict(bytes=6916,sha256='e4e0539acec1b33c31ff96e0d546ebfe093745a4ba6d7020d972aef3dcb448a8'),'whole actual u8 view')
 relation=enc(dict(schema='heptatorch.bulk-io.formal.canonical-u8-view-relation.v1',function='to_view_sync_requires',before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=after.decode()),provider='scan3920v1_25',parent_whole_canonical_relation=pin(old_view),actual_runtime=pin(core),native_qualification=None))
 write(W/'inputs/CANONICAL_FUNCTION_INVERSE.json',relation)
 souget=(OLDROOT/'SOUGET_COMPLETE_FUNCTION_INVERSE.json').read_bytes()
 need(pin(souget)==dict(bytes=4736,sha256='64f7ab7f9a350bfe4e4bbbdc5fb3a096e204eefd8c3b9cc7f01d60e3ec1c1ad3'),'whole unchanged so_uget relation');write(W/'inputs/SOUGET_COMPLETE_FUNCTION_INVERSE.json',souget)
 rows=[]
 def derive(parent,name,extra):
  before=(P/parent).read_bytes();current=before;steps=[]
  def edit(a,b,count=None):
   nonlocal current
   if isinstance(a,str):a=a.encode()
   if isinstance(b,str):b=b.encode()
   found=current.count(a);need(found>0 and (count is None or found==count),'exact derive count '+name+': '+repr(a[:100]))
   for _ in range(found):
    old=current;at=old.index(a);current=old[:at]+b+old[at+len(a):]
    need(current[:at]+a+current[at+len(b):]==old,'whole immediate inverse')
    steps.append(dict(offset=at,before=pin(old),after=pin(current),old_utf8=a.decode(),new_utf8=b.decode()))
  common=[
   ('heptatorch-physical-cursor-formal-v1','heptatorch-physical-cursor-u8-bulk-formal-v1'),
   ('current110_capacity_souget_physical_cursor','current110_capacity_souget_physical_u8_bulk_io'),
   ('current110-capacity-souget-physical-cursor','current110-capacity-souget-physical-u8-bulk-io'),
   ('capacity-souget-physical-cursor','capacity-souget-physical-u8-bulk-io'),
   ('heptatorch.physical-cursor-formal','heptatorch.physical-u8-bulk-io-formal')]
  for a,b in common:
   if a.encode()in current:edit(a,b)
  for a,b,count in extra:edit(a,b,count)
  reverse=current
  for step in reversed(steps):
   a=step['old_utf8'].encode();b=step['new_utf8'].encode();at=step['offset']
   need(pin(reverse)==step['after']and reverse[at:at+len(b)]==b,'full inverse input');reverse=reverse[:at]+a+reverse[at+len(b):];need(pin(reverse)==step['before'],'full inverse output')
  need(reverse==before,'entire parent restored')
  ast.parse(current);compile(current,name,'exec')
  write(W/name,current)
  document=enc(dict(schema='heptatorch.bulk-io.formal-controller-full-derivation.v1',parent=str(P/parent),output=name,before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(current),whole_utf8=current.decode()),steps=steps,complete_forward_and_reverse=True,limits_changed=False,native_executed=False))
  inv='COMPLETE_'+name.replace('.','_')+'_DERIVATION.json';write(W/inv,document)
  rows.append(dict(parent=parent,name=name,before=pin(before),after=pin(current),inverse=inv,inverse_pin=pin(document),edits=len(steps)))
  return current
 profile_old="dict(bytes=25886,sha256='3af3ba7a0103b74dba3efdab9e8b9fc7f9c581f4f4ed6944aba8246df8b45da8')"
 profile_new="dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263')"
 owner_old="{'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}"
 owner_new="{'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'}"
 view_old="dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1')"
 view_new="dict(bytes=6916,sha256='e4e0539acec1b33c31ff96e0d546ebfe093745a4ba6d7020d972aef3dcb448a8')"
 counts=[('26596','26588',None),('210388','210372',None),('==66','==58',None)]
 prep_extra=[
  ("root_package=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1/root-fixed-inputs/source/package')","root_package=Path("+repr(str(S))+")",1),
  ("root_control=Path("+repr(str(OLDROOT))+")","root_control=Path("+repr(str(W/'inputs'))+")",1),
  (profile_old,profile_new,1),(owner_old,owner_new,1),
  ("dict(bytes=27370,sha256='657ddd72f48646709869cf246eb2320dae09d5831a149301663ab4dc2b47a5e8')","dict(bytes="+str(len(relation))+",sha256="+repr(pin(relation)['sha256'])+")",1),
  (view_old,view_new,1),*counts,
  ('actual Owner imported call count66','actual Owner imported call count58',1),
  ('BIND_EXISTING_ROOT_DIAGNOSTIC.py','BIND_EXISTING_BULK_DIAGNOSTIC.py',0)]
 prep_extra=[x for x in prep_extra if x[2]!=0]
 derive('PREPARE_FORMAL_PHYSICAL_CURSOR.py','PREPARE_FORMAL_BULK_IO.py',prep_extra)
 derive('CHECK_FORMAL_PHYSICAL_CURSOR.template.py','CHECK_FORMAL_BULK_IO.template.py',[(profile_old,profile_new,1),(owner_old,owner_new,1),(view_old,view_new,1),*counts,('actual Owner66 imported calls','actual Owner58 imported calls',1),('owners_external_calls=66','owners_external_calls=58',1)])
 derive('FINALIZE_FORMAL_PHYSICAL_CURSOR.py','FINALIZE_FORMAL_BULK_IO.py',[])
 newnative='/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/native-build-v2'
 binding_extra=[
  ("SOURCE=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1/root-fixed-inputs/source/package')","SOURCE=Path("+repr(str(S))+")",1),
  ("RECORDED_SOURCE=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/source/package')","RECORDED_SOURCE=Path("+repr(str(S))+")",1),
  ("NATIVE_ROOT=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1/root-fixed-inputs/native')","NATIVE_ROOT=Path("+repr(newnative)+")",1),
  ("CONTROL=Path("+repr(str(OLDROOT))+")","CONTROL=Path("+repr(str(C))+")",1),
  (profile_old,profile_new,2),
  ("'NATIVE_BUILD_REPORT.json'","'NATIVE_BUILD_REPORT_V2.json'",1),
  ("dict(bytes=430999,sha256='1ac388f3659c84c1e4cb4b3fdcac0419485da640fdfffca22920f62e8aeb30df')","dict(bytes=388885,sha256='9dcd160bccdd6345ebcddc57f0349b4046423d3dadd4299b55a70b60df0ffcba')",1),
  ("'SOURCE_PREPARATION_REPORT.json'","'SOURCE_PREPARATION_REPORT_V5.json'",1),
  ("r['original64_objects']","r['parent64_objects']",2),
  ("x['name']=='scan3920v1_25'","x['name']=='owners'",1),
  ("dict(bytes=16777216,sha256='8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241')","dict(bytes=16773120,sha256='951c2c4c36cd2530b650d775b24971465854ce72ba43639ace2a623ac8422a69')",1),
  ("len(native)==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==0","len(native)+4096==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==4096",1),
  ("image_headroom_bytes=0","image_headroom_bytes=4096",1)]
 derive('BIND_EXISTING_ROOT_DIAGNOSTIC.py','BIND_EXISTING_BULK_DIAGNOSTIC.py',binding_extra)
 derive('RUN_FORMAL_READ_CHECKS.py','RUN_FORMAL_READ_CHECKS.py',[('BIND_EXISTING_ROOT_DIAGNOSTIC.py','BIND_EXISTING_BULK_DIAGNOSTIC.py',1)])
 derive('RUN_LOCAL_BRIDGE_CHECKS.py','RUN_LOCAL_BRIDGE_CHECKS.py',[])
 derive('INSTALL_EXACT_FORMAL_PREREQUISITES.py','INSTALL_EXACT_FORMAL_PREREQUISITES.py',[])
 r54=json.loads((P/'R54_FIXED_INPUTS.json').read_bytes())
 for x in r54:x['path']=x['path'].replace('heptatorch-physical-cursor-formal-v1','heptatorch-physical-cursor-u8-bulk-formal-v1')
 write(W/'R54_FIXED_INPUTS.json',enc(r54))
 write(W/'DERIVATION_REPORT.json',enc(dict(schema='heptatorch.bulk-io.formal-controls-derivation.v1',status='PASS_COMPLETE_SEVEN_CONTROLLER_DERIVATIONS',files=rows,canonical_view_relation=pin(relation),original3043_population=3043,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,native_executed=False,formal_source_executed=False)))
 print(json.dumps(dict(status='PASS_COMPLETE_SEVEN_CONTROLLER_DERIVATIONS',controllers=len(rows),edits=sum(x['edits']for x in rows),view_relation=pin(relation)),sort_keys=True))
if __name__=='__main__':main()


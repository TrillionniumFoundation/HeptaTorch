#!/usr/bin/env python3
"""Read-only custody of completed legal-prefix, VM, and source observations."""
import base64, hashlib, io, json, os, resource, signal, stat, struct, time, zipfile, zlib
from pathlib import Path

ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
OUT=ROOT/'scoped-planner-diagnostics-custody-v1'
TREES=(
 'legal-prefix-native-v1','legal-prefix-process-v1',
 'first-step-original-VM-v1','first-step-original-VM-process-v1',
 'first-step-repaired-VM-v1','first-step-repaired-VM-process-v1',
 'first-step-repaired-VM-v2','first-step-repaired-VM-process-v2',
)
SOURCE_FILES=(
 'actual-source-planner-v1/REQUEST.json','actual-source-planner-v1/TERMINAL.json',
 'actual-source-planner-v1/stdout.bin','actual-source-planner-v1/stderr.bin',
 'actual-source-planner-v1/result/REPORT.json','actual-source-planner-v1/result/ENTRY.py',
 'actual-source-planner-v1/result/SOURCE_REPORT.json','actual-source-planner-v1/result/PARENT_SOURCE_REPORT.json',
 'actual-source-planner-v1/result/ALL64_CENSUS.json','actual-source-planner-v1/result/COMPLETE_BODY_RELATIONS.json',
 'actual-source-planner-v1/result/COMPLETE_SOURCE_RELATION.json.zlib',
 'scoped-planner-independent-readback-v1/REPORT.json','scoped-planner-independent-readback-v1/ENTRY.py',
)

def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def identity(s):return {k:getattr(s,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode')}
def read(p):
 need(p.is_absolute(),'absolute original');a=p.lstat();need(stat.S_ISREG(a.st_mode),'regular original only')
 with p.open('rb') as f:
  need(identity(os.fstat(f.fileno()))==identity(a),'open original identity');b=f.read();need(f.read()==b'','actual original EOF');z=os.fstat(f.fileno())
 need(identity(a)==identity(z)==identity(p.lstat()),'whole original stable');return b,identity(a)
def put(p,b):
 with p.open('xb') as f:need(f.write(b)==len(b),'whole create-only write')
 need(read(p)[0]==b,'whole output readback')
def population():
 rows=[]
 for name in TREES:
  root=ROOT/name;need(root.is_dir() and not root.is_symlink(),'original tree exists')
  for p in sorted(root.rglob('*')):
   need(not p.is_symlink(),'unaliased original tree')
   if p.is_file():rows.append(p)
 rows.extend(ROOT/n for n in SOURCE_FILES)
 need(len(rows)==len(set(rows)),'unique complete originals');return sorted(rows,key=lambda p:p.relative_to(ROOT).as_posix())
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 wall,cpu=time.monotonic(),time.process_time();OUT.mkdir(exist_ok=False)
 originals={};members=[]
 for p in population():
  b,physical=read(p);name=p.relative_to(ROOT).as_posix();originals[name]=(b,physical);members.append(dict(path=name,content=pin(b),physical=physical))
 bio=io.BytesIO()
 with zipfile.ZipFile(bio,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
  for row in members:
   zi=zipfile.ZipInfo(row['path'],date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.create_system=3;zi.external_attr=row['physical']['st_mode']<<16;z.writestr(zi,originals[row['path']][0])
 archive=bio.getvalue();put(OUT/'COMPLETE_ORIGINALS.zip',archive)
 part_rows=[]
 for i,at in enumerate(range(0,len(archive),65536)):
  b=archive[at:at+65536];body=enc(dict(schema='heptatorch.exact-byte-carrier-part.v1',index=i,offset=at,decoded=pin(b),base64=base64.b64encode(b).decode()));name=f'part-{i:04d}.json';put(OUT/name,body);part_rows.append(dict(path=name,content=pin(body),decoded=pin(b),index=i,offset=at))
 restored=bytearray()
 for row in part_rows:
  body=read(OUT/row['path'])[0];need(pin(body)==row['content'],'whole carrier part pin');value=json.loads(body);b=base64.b64decode(value['base64'],validate=True);need(value['offset']==len(restored) and value['index']==row['index'] and pin(b)==value['decoded']==row['decoded'],'exact ordered carrier');restored.extend(b)
 need(bytes(restored)==archive==read(OUT/'COMPLETE_ORIGINALS.zip')[0],'complete carrier exact inverse')
 checks=[]
 with zipfile.ZipFile(io.BytesIO(bytes(restored))) as z:
  need([i.filename for i in z.infolist()]==[r['path'] for r in members],'complete original population')
  for info,row in zip(z.infolist(),members):
   at=info.header_offset;head=struct.unpack_from('<IHHHHHIIIHH',archive,at);need(head[0]==0x04034b50,'local header');body_at=at+30+head[-2]+head[-1];comp=archive[body_at:body_at+info.compress_size]
   need(info.compress_type==zipfile.ZIP_DEFLATED,'fixed raw DEFLATE');d=zlib.decompressobj(-15);b=d.decompress(comp)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'full raw DEFLATE EOF')
   need(len(b)==info.file_size and zlib.crc32(b)&0xffffffff==info.CRC and b==z.read(info)==originals[row['path']][0] and pin(b)==row['content'],'complete body CRC/hash/bytes')
   need((info.external_attr>>16)==row['physical']['st_mode'],'original mode');checks.append(dict(path=row['path'],complete_body_equal=True,raw_deflate_EOF=True,CRC32=info.CRC,content=pin(b)))
 need([p.relative_to(ROOT).as_posix() for p in population()]==[r['path'] for r in members],'original tree population unchanged')
 for name,(b,physical) in originals.items():after,identity_after=read(ROOT/name);need(after==b and identity_after==physical,'whole original bytes and physical observations unchanged')
 index=dict(schema='heptatorch.scoped-planner-complete-diagnostics-custody.v1',archive=pin(archive),parts=part_rows,members=members,complete_member_readback=checks,original_members=len(members),original_decoded_bytes=sum(r['content']['bytes'] for r in members),scope=dict(original_legal_prefix=True,original_VM_postreader_failure_retained=True,core_only_VM_missing_provider_failure_retained=True,linked_original_provider_VM_success_separate=True,source113_bodies_reconstructible_by_separate_complete_proof=True,source_package_not_duplicated_in_this_carrier=True,no_original_modified=True,new_native_or_VM_execution=False))
 put(OUT/'INDEX.json',enc(index));elapsed,cpu_elapsed=time.monotonic()-wall,time.process_time()-cpu;need(cpu_elapsed<=60 and elapsed<=90,'original read-only custody limits')
 report=dict(status='PASS_COMPLETE_ORIGINAL_DIAGNOSTICS_CARRIER_AND_EXACT_INVERSE',archive=pin(archive),INDEX=pin(read(OUT/'INDEX.json')[0]),parts=len(part_rows),members=len(members),decoded_bytes=index['original_decoded_bytes'],whole_original_bytes_and_physical_unchanged=True,complete_crc_sha_git_raw_deflate_EOF=True,CPU_seconds=cpu_elapsed,wall_seconds=elapsed,source_VM_execution=False,native_execution=False,full_Owner_qualification=False,aggregate_cgroup_qualification=False)
 put(OUT/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()

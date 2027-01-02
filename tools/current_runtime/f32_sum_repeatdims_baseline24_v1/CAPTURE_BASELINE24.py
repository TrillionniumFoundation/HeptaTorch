#!/usr/bin/env python3
"""Read-only complete custody of the four finished lawful executions."""
import base64,hashlib,json,os,stat,time,zipfile
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT=Path(__file__).resolve().parent
RAW=Path('/tmp/heptatorch-precision-f32-repeatdims-v1')
OUT=Path('/tmp/heptatorch-precision-f32-repeatdims-custody-v1')
EXECUTIONS=[('reference-rank3-v1',12,0,'259320612cb494b8af2d68ef9e18b59eab1d0f99'),('reference-rank4-v1',12,0,'adfee95fc55a16427f5dd1689ae3f706200bb044'),('native-rank3-baseline-v1',6,24,'949662b194b84ee0115b80a0dc43eeaccf6b0342'),('native-rank4-baseline-v1',7,20,'17911796d12b0156a3cfc9c0e830a5dd06a42cb5')]
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def files(root):
 result=[]
 for p in root.rglob('*'):
  assert not p.is_symlink()
  if p.is_file():result.append(p)
 return sorted(result)
def main():
 start=time.monotonic();cpu=time.process_time();OUT.mkdir(exist_ok=False);selection={};execution_rows=[]
 for name,passed,diffs,expected_git in EXECUTIONS:
  result=RAW/name/'result';report=(result/'REPORT.json').read_bytes();assert pin(report)['git_blob_sha']==expected_git and report==(ROOT/name/'REPORT.json').read_bytes();r=json.loads(report);t=json.loads((ROOT/name/'process/TERMINAL.json').read_bytes());assert r['completed_cases']==12 and r['passed_cases']==passed and r['completed_stages']==36 and r['differences']==diffs
  assert t['stdout_EOF']and t['stderr_EOF']and t['cleanup_complete']and not t['timed_out']and t['exit_code']==(0 if name.startswith('reference')else 1)
  for case in r['cases']:
   assert case['finish_ok']and len(case['stages'])==3
   for leaf,want in case.get('complete_saved_files',{}).items():assert pin((result/('case-%02d'%case['case'])/leaf).read_bytes())==want
  for p in files(result):selection['executions/'+name+'/result/'+p.relative_to(result).as_posix()]=p
  for p in files(ROOT/name/'process'):selection['executions/'+name+'/process/'+p.relative_to(ROOT/name/'process').as_posix()]=p
  execution_rows.append(dict(name=name,report=pin(report),terminal=pin((ROOT/name/'process/TERMINAL.json').read_bytes()),cases=12,completed_stages=36,passed_cases=passed,differences=diffs,execution_status=r['status']))
 for p in files(ROOT/'prepared-v1'):selection['controls/'+p.relative_to(ROOT).as_posix()]=p
 for n in ['PREPARE_REPEAT24.py','PREPARATION_REPORT.json','PREPARE_REFERENCE_REQUESTS.py','PREPARE_NATIVE_BASELINE.v2.py','COMPLETE_RESTORED_BINDING_CONTROL_RELATION.json','NATIVE_PREPARATION_REPORT.v2.json','AUDIT_ITERATOR_GEOMETRY.py','TENSORITERATOR_GEOMETRY_REPORT.json','TensorIteratorInternal.h','LOCALIZE_SITE_ONCE.v3.py','COMPLETE_SITE_COPY_CONTROL_RELATION.json','CAPTURE_BASELINE24.py']:
  selection['controls/'+n]=ROOT/n
 for n in ['TensorIterator.cpp','TensorIteratorReduce.cpp','SumKernel.cpp','LICENSE']:selection['upstream/'+n]=B/'precision/f32-broadcast-sum-order-v1/upstream'/n
 for p in files(ROOT/'site-localization-v3'):
  if p.name!='COMPLETE_COPY_CENSUS.zlib.json':selection['site-recovery/'+p.name]=p
 site=Path('/tmp/heptatorch-fixed-torch215-repeat-sum-local-v3');selection['site-recovery/LOCALIZED_SITE_MANIFEST.json']=site/'LOCALIZED_SITE_MANIFEST.json';selection['site-recovery/COMPLETE_COPY_CENSUS.json.zlib']=site/'COMPLETE_COPY_CENSUS.json.zlib'
 manifest=[];before={};total=0
 for name,p in sorted(selection.items()):
  ph=physical(p);b=p.read_bytes();assert physical(p)==ph;row=dict(path=name,original_path=str(p),content=pin(b),physical_decimal_strings=ph);manifest.append(row);before[name]=(row['content'],ph);total+=len(b)
 assert total<=67108864 and len(manifest)==len(selection)
 mb=enc(dict(schema='heptatorch.repeat24.finished-originals-manifest.v1',files=manifest,files_count=len(manifest),bytes=total,executions=execution_rows,scope='Complete four original executions and their frozen controls. The two native numerical FAIL results remain FAIL. No new native/reference/VM execution. Full site bytes are represented by the independently verified complete manifest/census, not included as 794MB copies.'))
 put(OUT/'COMPLETE_ORIGINALS.MANIFEST.json',mb);zpath=OUT/'complete.zip'
 with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for name,p in sorted(selection.items()):z.write(p,name)
  z.writestr('COMPLETE_ORIGINALS.MANIFEST.json',mb)
 members=[]
 with zipfile.ZipFile(zpath)as z:
  assert z.namelist()==sorted(selection)+['COMPLETE_ORIGINALS.MANIFEST.json']and z.testzip()is None
  for info in z.infolist():
   b=z.read(info);want=mb if info.filename=='COMPLETE_ORIGINALS.MANIFEST.json'else selection[info.filename].read_bytes();assert b==want;members.append(dict(path=info.filename,content=pin(b),CRC=info.CRC,compress_size=info.compress_size,zip_flags=info.flag_bits))
 for name,p in selection.items():assert pin(p.read_bytes())==before[name][0]and physical(p)==before[name][1]
 zb=zpath.read_bytes();parts=[];chunk=196608
 for i,offset in enumerate(range(0,len(zb),chunk)):
  raw=zb[offset:offset+chunk];j=enc(dict(schema='heptatorch.complete-capsule.contiguous-part.v1',index=i,offset=offset,decoded=pin(raw),base64=base64.b64encode(raw).decode()));p=OUT/'parts'/('part-%04d.json'%i);put(p,j);parts.append(dict(path=p.relative_to(OUT).as_posix(),index=i,offset=offset,decoded=pin(raw),content=pin(j)))
 inverse=b''.join(base64.b64decode(json.loads((OUT/r['path']).read_bytes())['base64'],validate=True)for r in parts);assert inverse==zb
 index=dict(schema='heptatorch.repeat24.complete-custody.v1',status='PASS_COMPLETE_ORIGINAL_BYTES_CUSTODY_ONLY',archive=pin(zb),manifest=pin(mb),members=members,parts=parts,executions=execution_rows,all_originals_after_equal=True,whole_zip_CRC_and_member_readback=True,whole_transport_inverse_equal=True,original_files=len(manifest),original_bytes=total,zip_members=len(members),new_reference_execution=False,new_native_execution=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 ib=enc(index);put(OUT/'INDEX.json',ib);put(ROOT/'BASELINE_COMPLETE_CUSTODY_INDEX.json',ib);print(json.dumps({k:index[k]for k in ['status','original_files','original_bytes','zip_members','archive','CPU_seconds','wall_seconds']},sort_keys=True),flush=True)
if __name__=='__main__':main()

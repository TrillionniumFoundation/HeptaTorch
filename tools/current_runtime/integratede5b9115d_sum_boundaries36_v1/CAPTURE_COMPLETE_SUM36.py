#!/usr/bin/env python3
"""Read and preserve the six completed ordinary API cohorts; never run a model."""
import base64,hashlib,json,os,zipfile
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
S=B/'precision/f32-sum-boundary-v1'
T=Path('/tmp/heptatorch-precision-f32-sum-boundary-v1')
O=Path('/tmp/heptatorch-precision-f32-sum-boundary-custody-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 assert not O.exists();selected={};executions=[]
 def add(name,p):
  p=Path(p);assert name not in selected and p.is_file()and not p.is_symlink();selected[name]=p
 for p in sorted(S.iterdir()):
  if p.is_file()and(p.suffix=='.py'or p.name in('PLAN36.json','SOURCE_PREFLIGHT.json','COMPLETE_OUTER_RELATION.json','TRAINING4_IO_REHOUSING_RECEIPT.json')):add('controls/'+p.name,p)
 for process in ('plan-process-v1','setup-process-v1','training-io-rehousing-process-v1'):
  for p in sorted((S/process).rglob('*')):
   if p.is_file():add('preparations/'+process+'/'+p.relative_to(S/process).as_posix(),p)
 for role in ('reference','native'):
  for cohort,n in (('short',20),('layout',12),('long',4)):
   key=role+'-'+cohort+'-v1';qpath=S/(key+'.REQUEST.json');q=json.loads(qpath.read_bytes());report=S/key/'REPORT.json';terminal=S/key/'process/TERMINAL.json';r=json.loads(report.read_bytes());term=json.loads(terminal.read_bytes());expected=not(role=='native'and cohort=='layout')
   assert r['completed_cases']==n and r['completed_stages']==3*n and r['observed_original_resource_bounds']is True
   assert r['passed_cases']==(n if expected else 10)and r['status']==('PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'if role=='reference'else'PASS_COMPLETE_NATIVE_SUM_COHORT'if expected else'FAIL_COMPLETE_SUM_COHORT')
   assert term['exit_code']==(0 if expected else 1)and term['stdout_EOF']is True and term['stderr_EOF']is True and term['cleanup_complete']is True and term['retry_count']==0
   assert term['actual_child_CPU_seconds']<=90 and term['elapsed_seconds']<=150
   out=Path(q['output']);assert out==T/key/'result'and(out/'REPORT.json').read_bytes()==report.read_bytes()
   add('executions/'+key+'/original-request.json',qpath);add('executions/'+key+'/persistent-REPORT.json',report)
   for root,label in ((S/key/'process','process'),(out,'result')):
    for p in sorted(root.rglob('*')):
     if p.is_file():add('executions/'+key+'/'+label+'/'+p.relative_to(root).as_posix(),p)
   executions.append(dict(identity=key,status=r['status'],cases=n,passed_cases=r['passed_cases'],stages=r['completed_stages'],frames=r.get('frames'),actual_public53=r.get('actual_public53'),differences=r.get('differences'),report=pin(report.read_bytes()),terminal=pin(terminal.read_bytes()),CPU_seconds=term['actual_child_CPU_seconds'],wall_seconds=term['elapsed_seconds'],exit_code=term['exit_code']))
 # Complete small actual execution inputs; large source/native/site closures remain separately pinned.
 q=json.loads((S/'native-short-v1.REQUEST.json').read_bytes())
 for k in ('client_manifest','image_binding','machine'):add('inputs/'+k+'.json',q[k]['path'])
 manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());assert len(manifest)==16
 for name,w in sorted(manifest.items()):
  p=Path(q['client'])/'heptatorch'/name;assert pin(p.read_bytes())==w;add('inputs/client/heptatorch/'+name,p)
 qr=json.loads((S/'reference-short-v1.REQUEST.json').read_bytes());add('inputs/LOCALIZED_SITE_MANIFEST.json',qr['site_manifest']['path'])
 for name in ('SumKernel.cpp','LICENSE','ORIGIN.json'):add('fixed-upstream/'+name,B/'precision/f32-sum-order-v1/upstream'/name)
 rows=[]
 for name,p in sorted(selected.items()):
  ph=physical(p);b=p.read_bytes();assert physical(p)==ph;rows.append(dict(member=name,path=str(p),physical_decimal_strings=ph,**pin(b)))
 members=dict(schema='heptatorch.D5.sum36.complete-original-census.v1',rows=rows,original_count=len(rows),original_bytes=sum(x['bytes']for x in rows),executions=executions,external_closures='Exact original runtime, source113, native65 objects/image and full Torch installed tree are individually whole-read in the actual reports; this capsule keeps their complete original input manifests/binding, without copying those large closures.',native_application_scope='36 ordinary Tensor cases / 108 stages; 34 complete native PASS, two frozen adjacent failures. No damaged input, model VM, compiler, retry or new numerical oracle.')
 O.mkdir();mr=enc(members);put(O/'MEMBERS.json',mr)
 zp=O/'COMPLETE_ORIGINALS.zip'
 with zipfile.ZipFile(zp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for r in rows:
   p=Path(r['path']);assert physical(p)==r['physical_decimal_strings'];b=p.read_bytes();assert pin(b)=={k:r[k]for k in ('bytes','sha256','git_blob_sha')};z.writestr(r['member'],b)
  z.writestr('MEMBERS.json',mr)
 with zipfile.ZipFile(zp)as z:
  assert z.testzip()is None and len(z.infolist())==len(rows)+1 and set(z.namelist())==set(selected)|{'MEMBERS.json'}and z.read('MEMBERS.json')==mr
  for r in rows:
   p=Path(r['path']);assert physical(p)==r['physical_decimal_strings'];b=p.read_bytes();assert pin(b)=={k:r[k]for k in ('bytes','sha256','git_blob_sha')}and z.read(r['member'])==b
 raw=zp.read_bytes();assert len(raw)<=16777216;parts=[]
 for i,start in enumerate(range(0,len(raw),131072)):
  b=raw[start:start+131072];part=dict(schema='heptatorch.complete-originals.lossless-transport.v1',offset=start,base64=base64.b64encode(b).decode(),**pin(b));pr=enc(part);name='parts/part-%04d.json'%i;put(O/name,pr);parts.append(dict(path=name,offset=start,decoded_bytes=len(b),decoded_sha256=part['sha256'],**pin(pr)))
 rebuilt=bytearray()
 for w in parts:
  pr=(O/w['path']).read_bytes();assert pin(pr)=={k:w[k]for k in ('bytes','sha256','git_blob_sha')};j=json.loads(pr);b=base64.b64decode(j['base64'],validate=True);assert j['offset']==len(rebuilt)and pin(b)=={k:j[k]for k in ('bytes','sha256','git_blob_sha')};rebuilt.extend(b)
 assert bytes(rebuilt)==raw
 idx=dict(schema='heptatorch.D5.sum36.complete-custody-index.v1',members=pin(mr),zip=pin(raw),original_count=len(rows),original_bytes=members['original_bytes'],ZIP_members=len(rows)+1,parts=parts,all_originals_CRC_byte_exact=True,all_carriers_reconstructed_equal=True)
 put(O/'INDEX.json',enc(idx));report=dict(schema='heptatorch.D5.sum36.actual-custody.v1',status='PASS_COMPLETE_ORIGINALS_AND_ALL_BYTE_INVERSES',INDEX=pin(enc(idx)),members=pin(mr),zip=pin(raw),original_count=len(rows),original_bytes=members['original_bytes'],parts=len(parts),ZIP_members=len(rows)+1,executions=executions,all_originals_CRC_and_whole_bytes_equal=True,all_original_physical_entities_stable=True,all_transport_reconstructed_equal=True,no_Torch_native_or_VM_execution=True)
 put(O/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in ('status','original_count','original_bytes','parts','ZIP_members','zip')}))
if __name__=='__main__':main()

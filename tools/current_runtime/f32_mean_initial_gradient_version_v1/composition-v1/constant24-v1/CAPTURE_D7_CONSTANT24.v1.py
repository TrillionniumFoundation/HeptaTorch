#!/usr/bin/env python3
"""Lossless D7 ConstantLR24 actual27875 plus original preflight failure; no execution is repeated."""
import base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
L=Path(__file__).resolve().parent
S=L/'actual-native-v2'
C=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/constant-lr-v1')
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OUT=Path('/tmp/heptatorch-d7-constant24-custody-v1')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def physical(p):s=p.lstat();return{k:str(getattr(s,k))for k in FIELDS}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)));cpu,start=time.process_time(),time.monotonic();assert not OUT.exists();OUT.mkdir()
 roots={'actual-native24-v1':S,'actual-native24-preflight-failure-v1':L/'actual-native-v1','native-controls-v1':L/'controls-v2','native-controls-preflight-v1':L/'controls','client-source-v1':C/'d5-composition-v1/client16-v1'}
 pairs={}
 for prefix,root in roots.items():
  assert root.is_dir()and not root.is_symlink()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():pairs[prefix+'/'+p.relative_to(root).as_posix()]=p
 pairs.update({'actual-reference24-v1/result/REPORT.json':C/'actual-reference24-v1/result/REPORT.json','actual-reference24-v1/TERMINAL.json':C/'actual-reference24-v1/TERMINAL.json','external-fixed-inputs/PLAN24.json':C/'reference-controls-v1/PLAN24.json','external-fixed-inputs/NATIVE_IMAGE_BINDING.json':B/'root-integrated-runtime-v7/native-binding-v1/NATIVE_IMAGE_BINDING.json','external-fixed-inputs/MACHINE_REPORT.json':Path('/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/result/REPORT.json'),'external-fixed-inputs/SOURCE_REPORT.json':Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1/REPORT.json'),'external-fixed-inputs/PREPARE_D7_CONSTANT24.v1.py':L.parent/'PREPARE_D7_CONSTANT24.v1.py'})
 for p in sorted(L.iterdir()):
  if p.is_file()and p.suffix in('.py','.json'):pairs['controls/'+p.name]=p
 assert len(pairs)==len(set(pairs));assert len(list((S/'result').glob('case-*.RESULT.json')))==24
 records=[];initial={};source_report=json.loads((S/'result/REPORT.json').read_bytes());vm_report=json.loads((C/'actual-reference24-v1/result/REPORT.json').read_bytes())
 assert source_report['status']=='PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES'and source_report['passed_cases']==24 and source_report['completed_stages']==183;assert vm_report['status']=='PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE'and vm_report['completed_cases']==vm_report['passed_cases']==24 and vm_report['completed_stages']==183
 archive=OUT/'COMPLETE_PUBLIC24.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in pairs.items():
   st=physical(p);raw=p.read_bytes();assert physical(p)==st;initial[name]=st;mode=int(st['st_mode']);assert stat.S_ISREG(mode)
   row=dict(path=name,original_path=str(p),physical=st,content=pin(raw),CRC32='%08x'%(binascii.crc32(raw)&0xffffffff));records.append(row);zi=zipfile.ZipInfo(name);zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=mode<<16;z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  manifest=dict(schema='heptatorch.d7.constantlr.public24-complete-custody.v1',records=records,reference24_session=44434,native24_session=27875,zero_case_schema_preflight_failure_preserved=True,reference_stages=183,native_stages=183,no_new_native_or_Torch_execution=True,all_physical_fields_decimal_strings=True);mb=enc(manifest);z.writestr('MANIFEST.json',mb)
 rawzip=archive.read_bytes();archive_pin=pin(rawzip)
 with zipfile.ZipFile(archive)as z:
  assert set(z.namelist())==set(pairs)|{'MANIFEST.json'}and len(z.namelist())==len(pairs)+1;assert z.read('MANIFEST.json')==mb
  for row in records:
   body=z.read(row['path']);assert pin(body)==row['content'];zi=z.getinfo(row['path']);off=zi.header_offset;header=struct.unpack_from('<IHHHHHIIIHH',rawzip,off);assert header[0]==0x04034b50
   start_at=off+30+header[-2]+header[-1];compressed=rawzip[start_at:start_at+zi.compress_size]
   if zi.compress_type==8:
    dec=zlib.decompressobj(-15);decoded=dec.decompress(compressed)+dec.flush();assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and decoded==body
   else:assert zi.compress_type==0 and compressed==body
   p=pairs[row['path']];assert physical(p)==initial[row['path']]and pin(p.read_bytes())==row['content']
 parts=[];restored=hashlib.sha256();count=0
 for i,offset in enumerate(range(0,len(rawzip),393216)):
  body=rawzip[offset:offset+393216];data=dict(schema='heptatorch.complete-byte-part.v1',index=i,offset=offset,content=pin(body),base64=base64.b64encode(body).decode());raw=enc(data);name='parts/part-%04d.json'%i;write(OUT/name,raw);back=base64.b64decode(json.loads(raw)['base64'],validate=True);assert back==body;restored.update(back);count+=len(back);parts.append(dict(path=name,index=i,offset=offset,content=pin(raw),decoded=pin(body)))
 assert count==len(rawzip)and restored.hexdigest()==archive_pin['sha256']
 index=dict(schema='heptatorch.d7.constantlr.complete-public24-custody-index.v1',status='PASS_COMPLETE_BYTE_CUSTODY',archive=archive_pin,manifest=pin(mb),logical_files=len(records),ZIP_members=len(records)+1,expanded_bytes=sum(r['content']['bytes']for r in records)+len(mb),parts=parts,all_CRC_SHA_Git_DEFLATE_EOF_and_original_readback_equal=True,original_execution_qualification_not_extended=True,physical_decimal_strings=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=512<<20));assert index['CPU_seconds']<=60 and index['wall_seconds']<=90;write(OUT/'MANIFEST.json',mb);write(OUT/'INDEX.json',enc(index));small=L/'public24-custody-v1';small.mkdir();write(small/'INDEX.json',enc(index));write(small/'MANIFEST.json',mb);print(json.dumps({k:index[k]for k in('status','archive','logical_files','ZIP_members','expanded_bytes','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()

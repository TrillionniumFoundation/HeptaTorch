#!/usr/bin/env python3
"""Losslessly preserve the two actual source gates and both scalar VM runs.

This is a read-only evidence audit, not a replay of either execution.
"""
from pathlib import Path
import base64,hashlib,json,os,stat,struct,time,zipfile,zlib
R=Path(__file__).resolve().parent
O=R/'typed-evidence-capsule-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush()
 assert p.read_bytes()==b
 return pin(b)
def same(b,w):assert {k:pin(b)[k]for k in ('bytes','sha256')}=={k:w[k]for k in ('bytes','sha256')}
def inflate(b):
 d=zlib.decompressobj();out=d.decompress(b);out+=d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail;return out
def main():
 start=time.monotonic();assert not O.exists();O.mkdir();files={};observations=[]
 for version in (3,4):
  root=R/('actual-source-v%d'%version);report=json.loads((root/'result/REPORT.json').read_bytes());terminal=json.loads((root/'TERMINAL.json').read_bytes())
  assert report['status']=='PASS_COMPLETE113_STEPLR_SOURCE_ONLY'and terminal['status']=='PASS_SOURCE_ONLY'and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']
  packed=(root/'result/COMPLETE_SOURCE_RELATION.json.zlib').read_bytes();same(packed,report['relation']['encoded']);decoded=inflate(packed);same(decoded,report['relation']['decoded']);json.loads(decoded)
  for p in root.rglob('*'):
   if p.is_file()and('package'not in p.relative_to(root).parts or p.name=='PROFILE.json'):files[p.relative_to(R).as_posix()]=p
  observations.append({'scope':'source-v%d'%version,'report':pin((root/'result/REPORT.json').read_bytes()),'terminal':pin((root/'TERMINAL.json').read_bytes()),'complete_source_relation':{'encoded':pin(packed),'decoded':pin(decoded)},'status':report['status']})
 for version in (1,2):
  root=R/('actual-typed-components-v%d'%version);rb=(root/'result/REPORT.json').read_bytes();tb=(root/'TERMINAL.json').read_bytes();report=json.loads(rb);terminal=json.loads(tb)
  assert report['completed_cases']==18 and terminal['completed_cases']==18 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['child_reaped']and terminal['cleanup_complete']
  assert report['passed_cases']==(17 if version==1 else 18)and terminal['exit_code']==(1 if version==1 else 0)
  assert report['original_VM']=={'bytes':7092,'sha256':'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'}
  assert report['Torch_executed']is False and report['native_executed']is False and report['Owner_or_tensor_fixtures_used']is False
  traces=[]
  for row in report['cases']:
   p=root/'result'/('case-%02d.TRACE.json.zlib'%row['case']);packed=p.read_bytes();same(packed,row['trace']['encoded']);decoded=inflate(packed);same(decoded,row['trace']['decoded']);t=json.loads(decoded);assert t['steps']==row['steps'];traces.append({'path':p.relative_to(R).as_posix(),'encoded':pin(packed),'decoded':pin(decoded)})
  for row in report.get('special_cases',[]):
   p=root/'result'/('special-%03d.TRACE.json.zlib'%row['case']);packed=p.read_bytes();same(packed,row['trace']['encoded']);decoded=inflate(packed);same(decoded,row['trace']['decoded']);json.loads(decoded);assert row['status']=='PASS'and row['actual_hex']==row['expected_hex'];traces.append({'path':p.relative_to(R).as_posix(),'encoded':pin(packed),'decoded':pin(decoded)})
  if version==2:assert report['completed_special_cases']==report['passed_special_cases']==97
  for p in root.rglob('*'):
   if p.is_file():files[p.relative_to(R).as_posix()]=p
  observations.append({'scope':'typed-VM-v%d'%version,'report':pin(rb),'terminal':pin(tb),'status':report['status'],'complete_traces':traces,'old_failure_preserved':version==1,'session_numeric_id':97918 if version==1 else None,'new_session_id_note':None if version==1 else 'Tool session number unavailable after orchestrator reset; original request, terminal, PID/start_ticks and streams are preserved; execution was not repeated.'})
 archive=O/'ORIGINAL_TYPED_EVIDENCE.zip';census=[]
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for n,p in sorted(files.items()):
   s=p.stat();b=p.read_bytes();a=p.stat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)
   info=zipfile.ZipInfo(n,(2026,12,16,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(s.st_mode&0xffff)<<16;z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   census.append({'path':n,**pin(b),'original_physical_fields_decimal':[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]})
 raw=archive.read_bytes()
 with zipfile.ZipFile(archive)as z:
  assert len(z.infolist())==len(census)and len(set(z.namelist()))==len(census)
  for row,info in zip(census,z.infolist()):
   assert info.filename==row['path'];b=z.read(info);assert pin(b)=={k:row[k]for k in('bytes','sha256','git_blob_sha')}and files[info.filename].read_bytes()==b
   off=info.header_offset;assert raw[off:off+4]==b'PK\x03\x04';nl,el=struct.unpack_from('<HH',raw,off+26);pos=off+30+nl+el;compressed=raw[pos:pos+info.compress_size];d=zlib.decompressobj(-15);decoded=d.decompress(compressed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and decoded==b and zlib.crc32(b)&0xffffffff==info.CRC
 parts=[]
 for i,off in enumerate(range(0,len(raw),196608)):
  block=raw[off:off+196608];name='parts/part-%04d.json'%i;body=enc({'schema':'heptatorch.lossless-base64-transport.v1','index':i,'offset':off,'decoded':pin(block),'base64':base64.b64encode(block).decode()});parts.append({'path':name,**put(O/name,body),'index':i,'offset':off,'decoded':pin(block)})
 rebuilt=b''.join(base64.b64decode(json.loads((O/r['path']).read_bytes())['base64'],validate=True)for r in parts);assert rebuilt==raw
 index={'schema':'heptatorch.steplr.typed-evidence-capsule.v1','archive':pin(raw),'members':census,'parts':parts,'complete_member_count':len(census),'complete_decoded_bytes':sum(r['bytes']for r in census),'all_ZIP_CRC_SHA_DEFLATE_EOF_and_original_readback_equal':True,'all_parts_complete_inverse_equal':True,'observations':observations,'new_VM_native_Torch_executed':False,'numeric_scope':'Original HIA source VM and CPython scalar expressions; not a Torch scheduler or native application qualification.','old_reference55169':'FAIL_EXIT_MINUS9_UNKNOWN_CAUSE_PRESERVED_IN_MAIN_NOT_REPLAYED','wall_seconds':time.monotonic()-start}
 ir=put(O/'INDEX.json',index);print(json.dumps({'status':'PASS_COMPLETE_RAW_EVIDENCE_READBACK','index':ir,'archive':pin(raw),'members':len(census),'parts':len(parts)}),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())

#!/usr/bin/env python3
"""Lossless custody of an already completed lawful cohort; executes no model or image."""
import argparse,base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
COHORTS={'exponential12':(12,105),'rrelu18':(18,52),'steplr6':(6,47),'steplr8':(8,81)}
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();return {k:str(getattr(s,k))for k in FIELDS}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in('controls','execution','client-root','extra','output'):ap.add_argument('--'+k,type=Path,required=True)
 ap.add_argument('--name',choices=COHORTS,required=True);ap.add_argument('--original-session',type=int,required=True);ap.add_argument('--request-sha256',required=True);ap.add_argument('--extra-sha256',required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)));cpu,start=time.process_time(),time.monotonic()
 assert a.output.is_absolute()and not a.output.exists();a.output.mkdir(parents=True)
 qr=(a.controls/'REQUEST.json').read_bytes();q=json.loads(qr);assert pin(qr)['sha256']==a.request_sha256 and q['cohort']==dict(zip(('cases','stages'),COHORTS[a.name]))
 assert Path(q['worker_report_path'])==a.execution/'result/REPORT.json'and(a.execution/'process/REQUEST.json').read_bytes()==qr
 rr=(a.execution/'result/REPORT.json').read_bytes();tr=(a.execution/'process/TERMINAL.json').read_bytes();report=json.loads(rr);terminal=json.loads(tr)
 assert terminal['request']==pin(qr)and terminal['worker_report']==pin(rr)
 er=a.extra.read_bytes();assert pin(er)['sha256']==a.extra_sha256;extra=json.loads(er);assert extra['schema']=='heptatorch.d7.recovered-cohort-custody-extra.v1'
 roots={'execution':a.execution,'controls':a.controls,'client':a.client_root};pairs={}
 for prefix,root in roots.items():
  assert root.is_dir()and not root.is_symlink()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():pairs[prefix+'/'+p.relative_to(root).as_posix()]=p
 if 'arguments'in q:
  args=dict(zip(q['arguments'][::2],q['arguments'][1::2]));expected={'PLAN.json':Path(args['--plan']),'REFERENCE_REPORT.json':Path(args['--reference']),'NATIVE_IMAGE_BINDING.json':Path(args['--binding']),'MACHINE_REPORT.json':Path(args['--machine-report']),'CLIENT_MANIFEST.json':Path(args['--client-manifest'])}
 else:
  expected={label:Path(q[key]['path'])for key,label in(('plan','PLAN.json'),('reference','REFERENCE_REPORT.json'),('image_binding','NATIVE_IMAGE_BINDING.json'),('client_manifest','CLIENT_MANIFEST.json'))}
 for name,p in expected.items():pairs['external/'+name]=p
 for row in extra['files']:
  name=row['name'];assert name not in pairs and name.startswith('provenance/')and '..'not in Path(name).parts and '\\'not in name
  p=Path(row['path']);assert pin(p.read_bytes())==row['content'];pairs[name]=p
 pairs['provenance/CAPTURE_COMPLETE_RECOVERED_COHORT.v1.py']=Path(__file__).resolve();pairs['provenance/EXTRA_INPUTS.json']=a.extra
 initial={};records=[];archive=a.output/'COMPLETE_COHORT.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in pairs.items():
   st=physical(p);b=p.read_bytes();assert physical(p)==st;initial[name]=st;mode=int(st['st_mode']);assert stat.S_ISREG(mode)
   records.append(dict(path=name,original_path=str(p),physical=st,content=pin(b),CRC32='%08x'%(binascii.crc32(b)&0xffffffff)))
   zi=zipfile.ZipInfo(name);zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=mode<<16;z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  m=dict(schema='heptatorch.d7.recovered-complete-custody.v1',name=a.name,cohort=q['cohort'],original_native_session=a.original_session,original_status=report['status'],original_terminal_status=terminal['status'],records=records,no_new_native_Torch_or_VM_execution=True,all_physical_fields_decimal_strings=True,source_image_full_bodies_in_separate_D7_recovery_delivery=True,original_physical_identity_inherited=False);mb=enc(m);z.writestr('MANIFEST.json',mb)
 carrier=archive.read_bytes();archive_pin=pin(carrier)
 with zipfile.ZipFile(archive)as z:
  assert len(z.namelist())==len(set(z.namelist()))==len(records)+1 and set(z.namelist())==set(pairs)|{'MANIFEST.json'}and z.read('MANIFEST.json')==mb
  cursor=0
  for zi in sorted(z.infolist(),key=lambda x:x.header_offset):
   assert zi.header_offset==cursor and zi.flag_bits==0;h=struct.unpack_from('<IHHHHHIIIHH',carrier,cursor);assert h[0]==0x04034b50 and h[2]==0 and(h[3],h[6],h[7],h[8])==(zi.compress_type,zi.CRC,zi.compress_size,zi.file_size)
   ns=cursor+30;assert carrier[ns:ns+h[9]]==zi.filename.encode();begin=ns+h[9]+h[10];end=begin+zi.compress_size;assert end<=z.start_dir;compressed=carrier[begin:end]
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);body=d.decompress(compressed,zi.file_size+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
   else:assert zi.compress_type==0;body=compressed
   assert len(body)==zi.file_size and binascii.crc32(body)&0xffffffff==zi.CRC and z.read(zi.filename)==body
   if zi.filename=='MANIFEST.json':assert body==mb
   else:
    row=next(r for r in records if r['path']==zi.filename);assert pin(body)==row['content']and zi.external_attr>>16==int(row['physical']['st_mode'])
    p=pairs[zi.filename];assert physical(p)==initial[zi.filename]and p.read_bytes()==body
   cursor=end
  assert cursor==z.start_dir
 parts=[];restored=hashlib.sha256();count=0
 for i,offset in enumerate(range(0,len(carrier),393216)):
  body=carrier[offset:offset+393216];raw=enc(dict(schema='heptatorch.complete-byte-part.v1',index=i,offset=offset,content=pin(body),base64=base64.b64encode(body).decode()));name='parts/part-%04d.json'%i;put(a.output/name,raw)
  back=base64.b64decode(json.loads(raw)['base64'],validate=True);assert back==body;restored.update(back);count+=len(back);parts.append(dict(path=name,index=i,offset=offset,content=pin(raw),decoded=pin(body)))
 assert count==len(carrier)and restored.hexdigest()==archive_pin['sha256']
 index=dict(schema='heptatorch.d7.recovered-complete-custody-index.v1',status='PASS_COMPLETE_BYTE_CUSTODY',name=a.name,original_native_session=a.original_session,archive=archive_pin,manifest=pin(mb),logical_files=len(records),ZIP_members=len(records)+1,expanded_bytes=sum(r['content']['bytes']for r in records)+len(mb),parts=parts,all_CRC_SHA_Git_DEFLATE_EOF_and_original_readback_equal=True,original_execution_status_preserved=report['status'],physical_decimal_strings=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=512<<20))
 assert index['CPU_seconds']<=60 and index['wall_seconds']<=90;put(a.output/'MANIFEST.json',mb);put(a.output/'INDEX.json',enc(index));signal.alarm(0)
 print(json.dumps({k:index[k]for k in('status','name','archive','logical_files','ZIP_members','expanded_bytes','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()

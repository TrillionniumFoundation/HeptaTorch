#!/usr/bin/env python3
"""Capture a completed D7 scheduler execution losslessly; no native/VM/Torch is executed."""
import argparse,base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
L=Path(__file__).resolve().parent
B=Path('/workspace/library-files/heptatorch-execution-cp175')
CLIENT=B/'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1'
COHORTS={'multistep24':(24,204),'linear24':(24,166),'exponential12':(12,105)}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(p):s=p.lstat();return{k:str(getattr(s,k))for k in FIELDS}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--name',choices=COHORTS,required=True);ap.add_argument('--original-session',type=int,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)));cpu,start=time.process_time(),time.monotonic()
 assert a.output.is_absolute()and not a.output.exists();a.output.mkdir(parents=True)
 controls=L/'controls-v1'/a.name;execution=Path('/tmp/heptatorch-owner-d7-schedulers-v1')/a.name;q=json.loads((controls/'REQUEST.json').read_bytes());args=dict(zip(q['arguments'][::2],q['arguments'][1::2]));assert q['cohort']==dict(zip(('cases','stages'),COHORTS[a.name]))
 assert Path(q['worker_report_path'])==execution/'result/REPORT.json'and(execution/'process/REQUEST.json').read_bytes()==(controls/'REQUEST.json').read_bytes()
 report=json.loads((execution/'result/REPORT.json').read_bytes());terminal=json.loads((execution/'process/TERMINAL.json').read_bytes())
 assert terminal['request']==pin((controls/'REQUEST.json').read_bytes())and terminal['worker_report']==pin((execution/'result/REPORT.json').read_bytes())
 roots={'execution':execution,'controls':controls,'client':CLIENT};pairs={}
 for prefix,root in roots.items():
  assert root.is_dir()and not root.is_symlink()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():pairs[prefix+'/'+p.relative_to(root).as_posix()]=p
 pairs.update({'external/PLAN.json':Path(args['--plan']),'external/REFERENCE_REPORT.json':Path(args['--reference']),'external/NATIVE_IMAGE_BINDING.json':Path(args['--binding']),'external/MACHINE_REPORT.json':Path(args['--machine-report']),'external/MACHINE_TERMINAL.json':B/'root-integrated-runtime-v7/machine-process-v1/TERMINAL.json','external/SOURCE_REPORT.json':Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1/REPORT.json'),'provenance/PREPARATION_REPORT.json':L/'controls-v1/PREPARATION_REPORT.json','provenance/PREPARE_D7_SCHEDULERS3.v1.py':L/'PREPARE_D7_SCHEDULERS3.v1.py','provenance/CAPTURE_D7_SCHEDULER_COHORT.v1.py':Path(__file__).resolve()})
 wr=json.loads((controls/'COMPLETE_WORKER_RELATION.json').read_bytes());pairs['provenance/ORIGINAL_WORKER.py']=Path(wr['original']['path'])
 oldrequest=next(x for x in q['control_inputs']if x['path'].endswith('/'+('REQUEST.v2.json'if a.name=='exponential12'else'REQUEST.v1.json')));pairs['provenance/ORIGINAL_REQUEST.json']=Path(oldrequest['path']);assert pin(pairs['provenance/ORIGINAL_REQUEST.json'].read_bytes())==oldrequest['content']
 rt=Path(args['--reference']).parent.parent/'TERMINAL.json'
 if rt.is_file():pairs['external/REFERENCE_TERMINAL.json']=rt
 assert len(pairs)==len(set(pairs));records=[];initial={};archive=a.output/'COMPLETE_COHORT.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in pairs.items():
   st=physical(p);raw=p.read_bytes();assert physical(p)==st;initial[name]=st;mode=int(st['st_mode']);assert stat.S_ISREG(mode)
   records.append(dict(path=name,original_path=str(p),physical=st,content=pin(raw),CRC32='%08x'%(binascii.crc32(raw)&0xffffffff)))
   zi=zipfile.ZipInfo(name);zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=mode<<16;z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  manifest=dict(schema='heptatorch.d7.scheduler-complete-custody.v1',name=a.name,cohort=q['cohort'],original_native_session=a.original_session,original_status=report['status'],original_terminal_status=terminal['status'],records=records,no_new_native_Torch_or_VM_execution=True,all_physical_fields_decimal_strings=True,source_image_full_bodies_in_separate_original_D7_delivery=True);mb=enc(manifest);z.writestr('MANIFEST.json',mb)
 carrier=archive.read_bytes();archive_pin=pin(carrier)
 with zipfile.ZipFile(archive)as z:
  assert set(z.namelist())==set(pairs)|{'MANIFEST.json'}and len(z.namelist())==len(pairs)+1 and z.read('MANIFEST.json')==mb
  for row in records:
   body=z.read(row['path']);assert pin(body)==row['content'];zi=z.getinfo(row['path']);off=zi.header_offset;header=struct.unpack_from('<IHHHHHIIIHH',carrier,off);assert header[0]==0x04034b50
   begin=off+30+header[-2]+header[-1];compressed=carrier[begin:begin+zi.compress_size]
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);decoded=d.decompress(compressed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and decoded==body
   else:assert zi.compress_type==0 and compressed==body
   p=pairs[row['path']];assert physical(p)==initial[row['path']]and pin(p.read_bytes())==row['content']
 parts=[];restored=hashlib.sha256();count=0
 for i,offset in enumerate(range(0,len(carrier),393216)):
  body=carrier[offset:offset+393216];data=dict(schema='heptatorch.complete-byte-part.v1',index=i,offset=offset,content=pin(body),base64=base64.b64encode(body).decode());raw=enc(data);name='parts/part-%04d.json'%i;put(a.output/name,raw);back=base64.b64decode(json.loads(raw)['base64'],validate=True);assert back==body;restored.update(back);count+=len(back);parts.append(dict(path=name,index=i,offset=offset,content=pin(raw),decoded=pin(body)))
 assert count==len(carrier)and restored.hexdigest()==archive_pin['sha256']
 index=dict(schema='heptatorch.d7.scheduler-complete-custody-index.v1',status='PASS_COMPLETE_BYTE_CUSTODY',name=a.name,original_native_session=a.original_session,archive=archive_pin,manifest=pin(mb),logical_files=len(records),ZIP_members=len(records)+1,expanded_bytes=sum(r['content']['bytes']for r in records)+len(mb),parts=parts,all_CRC_SHA_Git_DEFLATE_EOF_and_original_readback_equal=True,original_execution_status_preserved=report['status'],physical_decimal_strings=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=512<<20))
 assert index['CPU_seconds']<=60 and index['wall_seconds']<=90;put(a.output/'MANIFEST.json',mb);put(a.output/'INDEX.json',enc(index));small=L/'custody-v1'/a.name;put(small/'INDEX.json',enc(index));put(small/'MANIFEST.json',mb);signal.alarm(0)
 print(json.dumps({k:index[k]for k in('status','name','archive','logical_files','ZIP_members','expanded_bytes','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()

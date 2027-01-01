#!/usr/bin/env python3
"""Restore all 601 captured originals; no native, Torch, or HIA model execution."""
import argparse, base64, hashlib, io, json, os, resource, signal, stat, time, zipfile, zlib
from pathlib import Path, PurePosixPath
INDEX=(10064,'9eb5249d9ec0b6e389b87f975a51d22fc281ad225a164e733d3ec8fe29368569')
ZIP=(3393379,'406964178c99dda6fa0f70f44ff28fb16f89776e40630d77c85d16109e092882')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'ordinary file');return[str(v)for v in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def read(p):
 v=physical(p);b=p.read_bytes();need(v==physical(p)and len(b)==int(v[4]),'stable full read');return b,v
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output')
 need(p.read_bytes()==b,'whole output readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--capsule',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();need(a.capsule.is_dir()and not a.output.exists(),'existing frozen inputs and fresh output')
 inputs=[]
 def fixed(p,want):
  b,v=read(p);need((len(b),pin(b)['sha256'])==want,'whole fixed input '+str(p));inputs.append(dict(path=str(p),content=pin(b),physical_decimal_strings=v));return b
 ir=fixed(a.capsule/'INDEX.json',INDEX);index=json.loads(ir)
 need(index['status']=='PASS_COMPLETE_CAPTURE_ONLY'and index['source_files']==601 and index['ZIP_members']==602 and index['decoded_bytes']==34799213,'entire fixed original population')
 need(index['all_source_final_full_reads']is True and index['all_ZIP_members_CRC_SHA_GitSHA_EOF']is True,'actual complete capture gates')
 need(len(index['parts'])==18,'all eighteen frozen parts')
 blocks=[];offset=0
 for i,row in enumerate(index['parts']):
  name='part-%03d.json'%i;need(row['file']==name and row['offset']==offset,'whole ordered transport')
  raw=fixed(a.capsule/name,(row['content']['bytes'],row['content']['sha256']));need(pin(raw)==row['content'],'whole transport Git identity')
  x=json.loads(raw);need(x['schema']=='heptatorch.complete-capsule.binary-part.v1'and x['encoding']=='base64'and x['offset']==offset,'exact transport record')
  part=base64.b64decode(x['data_base64'],validate=True);need(pin(part)==x['binary']==row['binary'],'complete decoded part identity');blocks.append(part);offset+=len(part)
 archive=b''.join(blocks);need((len(archive),pin(archive)['sha256'])==ZIP and pin(archive)==index['ZIP'],'entire exact archived bytes')
 censusraw=fixed(a.capsule/'CENSUS.json',(index['source_census']['bytes'],index['source_census']['sha256']));need(pin(censusraw)==index['source_census'],'whole census identity');census=json.loads(censusraw)
 need(census['members']==601 and census['total_decoded_bytes']==34799213 and len(census['files'])==601,'complete member census')
 a.output.mkdir(parents=True);originals=a.output/'originals';originals.mkdir();members=[]
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  names=z.namelist();need(len(names)==len(set(names))==602 and set(names)==set(census['files'])|{'CAPTURE_CENSUS.json'},'entire member names, uniqueness, and no unlisted file')
  need(z.read('CAPTURE_CENSUS.json')==censusraw,'exact inner census raw bytes')
  for name,row in census['files'].items():
   pp=PurePosixPath(name);need(str(pp)==name and not pp.is_absolute()and '..'not in pp.parts and '\\'not in name,'normalized ordinary relative member')
   info=z.getinfo(name);need(not info.is_dir()and not(info.flag_bits&1)and stat.S_ISREG(info.external_attr>>16),'unencrypted ordinary full member')
   raw=z.read(name);need(pin(raw)=={k:row[k]for k in('bytes','sha256','git_blob_sha')}and zlib.crc32(raw)&0xffffffff==row['crc32']==info.CRC,'complete decoded SHA/Git/CRC/EOF')
   target=originals.joinpath(*pp.parts);put(target,raw);members.append(dict(name=name,content=pin(raw),new_physical_decimal_strings=physical(target)))
 need(sum(x['content']['bytes']for x in members)==34799213,'all original decoded bytes accounted')
 for row in inputs:
  raw,v=read(Path(row['path']));need(v==row['physical_decimal_strings']and pin(raw)==row['content'],'all transport originals stable through restore')
 for row in members:
  p=originals/row['name'];raw,v=read(p);need(v==row['new_physical_decimal_strings']and pin(raw)==row['content'],'all newly restored originals final whole reads')
 report=dict(schema='heptatorch.d42.adagrad20-sgd20.complete601-originals-restore.v1',status='PASS_COMPLETE_RESTORATION_ONLY',archive=pin(archive),original_INDEX=pin(ir),original_census=pin(censusraw),members=members,inputs=inputs,source_files=601,ZIP_members=602,decoded_bytes=34799213,all_members_CRC_SHA_GitSHA_EOF=True,new_physical_identity_not_historical_inode=True,original_physical_identity_only_in_exact_raw_census=True,native_executed=False,HIA_VM_executed=False,Torch_executed=False,application_qualification_inherited=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,outer=120,AS=536870912,nice=19))
 need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'unchanged capture/restore limits');put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in('status','source_files','ZIP_members','decoded_bytes','CPU_seconds','wall_seconds')}),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())

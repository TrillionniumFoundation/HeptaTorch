#!/usr/bin/env python3
"""Capture the completed e157 Adagrad/SGD/RMSprop originals, without running tensor code."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary original')
 return {k:str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def read(p):
 ph=physical(p);b=p.read_bytes();need(physical(p)==ph and len(b)==int(ph['st_size']),'stable whole original read');return b,ph
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output');f.flush()
 need(p.read_bytes()==b,'whole output readback')
def name_ok(n):return bool(n)and not n.startswith('/')and '\\'not in n and all(q not in ('','..','.')for q in n.split('/'))
def info(name):
 z=zipfile.ZipInfo(name,(2020,1,1,0,0,0));z.compress_type=zipfile.ZIP_DEFLATED;z.external_attr=(stat.S_IFREG|0o644)<<16;return z
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--plan',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 wall,cpu=time.monotonic(),time.process_time();planraw,planph=read(a.plan);plan=json.loads(planraw)
 need(plan['schema']=='heptatorch.e157.completed-applications.predeclared-capture.v1','fixed declared plan')
 need(not a.output.exists()and plan['native_or_model_execution']is False,'new capture-only directory')
 files=plan['files'];need(0<len(files)<=2048,'bounded original population');need(sum(x['content']['bytes']for x in files)<=2147483648,'original decoded cap')
 names=[x['member']for x in files];need(len(names)==len(set(names))and all(name_ok(n)for n in names),'unique safe member names')
 root=Path(plan['complete_application_tree']);actual=[]
 for p in sorted(root.rglob('*')):
  need(not p.is_symlink(),'no source symlink')
  if p.is_file():actual.append(p.relative_to(root).as_posix())
 need(actual==plan['complete_application_tree_members'],'entire predeclared application tree, without omissions')
 needed={'originals/rmsprop/actual-native20-v1/process/TERMINAL.json', 'originals/adagrad/actual-native20-v1/process/TERMINAL.json', 'originals/adagrad/actual-native20-v1/result/REPORT.json', 'originals/rmsprop/actual-native20-v1/result/REPORT.json', 'originals/sgd/preparation-v2/actual-v1/result/REPORT.json', 'originals/sgd/actual-native20-v1/process/TERMINAL.json'}
 need(needed.issubset(names),'three completed original processes')
 a.output.mkdir(parents=True);census={};archive=a.output/'complete.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  for row in files:
   p=Path(row['path']);b,ph=read(p);need(pin(b)==row['content']and ph==row['physical_decimal_strings'],'exact predeclared input '+row['member'])
   census[row['member']]=dict(content=pin(b),crc32=zlib.crc32(b)&0xffffffff,original_path=str(p),physical_decimal_strings=ph)
   z.writestr(info(row['member']),b)
  manifest=enc(dict(schema='heptatorch.e157.adagrad20-sgd20-rmsprop20.complete-original-census.v1',plan=pin(planraw),files=census,members=len(census),total_decoded_bytes=sum(x['content']['bytes']for x in files)))
  z.writestr(info('CAPTURE_CENSUS.json'),manifest)
 with zipfile.ZipFile(archive)as z:
  zz=z.infolist();need(len(zz)==len(census)+1 and len({x.filename for x in zz})==len(zz),'full unique ZIP population')
  need(set(z.namelist())==set(census)|{'CAPTURE_CENSUS.json'}and z.read('CAPTURE_CENSUS.json')==manifest,'whole census and member set')
  for name,row in census.items():
   b=z.read(name);need(pin(b)==row['content']and zlib.crc32(b)&0xffffffff==row['crc32'],'complete ZIP member CRC/hash/EOF')
 for row in files:
  b,ph=read(Path(row['path']));need(pin(b)==row['content']and ph==row['physical_decimal_strings'],'all final whole original readbacks')
 need(read(a.plan)==(planraw,planph),'plan final full readback');put(a.output/'CENSUS.json',manifest)
 zb,zph=read(archive);parts=[]
 for offset in range(0,len(zb),196608):
  b=zb[offset:offset+196608];name='part-%03d.json'%(offset//196608);raw=enc(dict(schema='heptatorch.complete-capsule.binary-part.v1',offset=offset,encoding='base64',binary=pin(b),data_base64=base64.b64encode(b).decode()))
  put(a.output/name,raw);parts.append(dict(file=name,offset=offset,binary=pin(b),content=pin(raw)))
 rebuilt=b''.join(base64.b64decode(json.loads((a.output/r['file']).read_bytes())['data_base64'],validate=True)for r in parts);need(rebuilt==zb,'complete transport inverse')
 report=dict(schema='heptatorch.e157.adagrad20-sgd20-rmsprop20.complete-original-custody.v1',status='PASS_COMPLETE_CAPTURE_ONLY',plan=pin(planraw),ZIP=pin(zb),ZIP_physical_decimal_strings=zph,source_census=pin(manifest),source_files=len(census),ZIP_members=len(census)+1,decoded_bytes=sum(x['content']['bytes']for x in files),parts=parts,all_source_final_full_reads=True,all_ZIP_members_CRC_SHA_GitSHA_EOF=True,Torch_executed=False,native_executed=False,HIA_VM_executed=False,application_results_reexecuted=False,physical_metadata_not_inferred_from_restored_files=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU=60,wall=90,outer=120,AS=536870912,nice=19))
 need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'original capture budget');put(a.output/'INDEX.json',enc(report));print(json.dumps({k:report[k]for k in ('status','ZIP','source_files','ZIP_members','decoded_bytes','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Archive every original diagnostic file with a full, independently read census."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path,PurePosixPath
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def stable(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),'ordinary unique full actual diagnostic file');b=p.read_bytes();z=p.lstat();keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns');need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys)and len(b)==a.st_size,'stable whole physical diagnostic input');return b,{'physical':[getattr(a,k)for k in keys],**pin(b),'git_blob_sha':git(b)}
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole capture record inverse');return pin(b)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--input',action='append',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--preset',type=int,default=9,choices=(6,9));a=p.parse_args();need(not a.output.exists(),'fresh complete diagnostic archive');a.output.mkdir(parents=True);started=time.monotonic();rows=[];names=set();archive=a.output/'COMPLETE_DIAGNOSTICS.tar.xz'
 with lzma.open(archive,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=a.preset)as compressed,tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as tar:
  for spec in a.input:
   label,path=spec.split('=',1);root=Path(path);need(root.is_dir()and label and'/'not in label and label not in names,'one exact input root label');names.add(label)
   for file in sorted(root.rglob('*')):
    if not file.is_file():continue
    body,row=stable(file);name=label+'/'+file.relative_to(root).as_posix();info=tarfile.TarInfo(name);info.size=len(body);info.mode=0o644;info.uid=info.gid=0;info.uname=info.gname='';info.mtime=0;tar.addfile(info,io.BytesIO(body));rows.append({'path':name,'original_path':str(file),**row})
 expected={r['path']:r for r in rows};need(len(expected)==len(rows),'all unique complete diagnostic members');seen=set();decoded=0
 with tarfile.open(archive,'r:xz')as tar:
  for info in tar:
   need(info.isfile()and info.name in expected and info.name not in seen,'every whole archive member exactly once');body=tar.extractfile(info).read();row=expected[info.name];need(pin(body)=={k:row[k]for k in('bytes','sha256')}and git(body)==row['git_blob_sha']and len(body)==info.size,'every archived complete input body SHA/Git/EOF inverse');seen.add(info.name);decoded+=len(body)
 need(seen==set(expected),'complete archive member exhaustion');raw,_=stable(archive);part_root=a.output/'transport';part_root.mkdir();parts=[]
 for index,offset in enumerate(range(0,len(raw),196608)):
  body=raw[offset:offset+196608];name='part%03d.json'%index;row={'schema':'heptatorch.complete-diagnostic-archive-part.v1','index':index,'offset':offset,'archive':pin(raw),'decoded':pin(body),'base64':base64.b64encode(body).decode()};part_pin=save(part_root/name,row);encoded=(part_root/name).read_bytes();parts.append({'name':name,'index':index,'offset':offset,'decoded':pin(body),**part_pin,'git_blob_sha':git(encoded)})
 inverse=b''.join(base64.b64decode(json.loads((part_root/r['name']).read_bytes())['base64'],validate=True)for r in parts);need(inverse==raw,'entire archive transport forward inverse')
 census={'schema':'heptatorch.complete-original-diagnostic-custody.v1','archive':pin(raw),'members':rows,'member_count':len(rows),'decoded_bytes':decoded,'all_original_member_SHA_GitSHA_EOF_checked':True,'all_actual_historical_physical_versions_retained':True,'all_archived_bytes_full_inverse':True,'runtime_qualified':False};cp=save(a.output/'CENSUS.json',census);mp=save(a.output/'PARTS.json',{'archive':pin(raw),'parts':parts,'whole_archive_inverse_equal':True});report={'status':'PASS_COMPLETE_DIAGNOSTIC_ARCHIVE_CAPTURE_ONLY','archive':pin(raw),'member_count':len(rows),'decoded_bytes':decoded,'census':cp,'parts_manifest':mp,'part_count':len(parts),'elapsed_seconds':time.monotonic()-started,'native_executed':False,'Torch_executed':False,'runtime_qualified':False};save(a.output/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Capture exact complete source relations and originals; no HIA/native execution."""
import argparse,base64,hashlib,json,os,re,resource,signal,time,zipfile
from pathlib import Path
D=Path('/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1')
ROOT='source82/tools/current_runtime/source/'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.stat();return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole readback')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);start=time.process_time();wall=time.monotonic()
 out=D/'source-custody-v1';out.mkdir()
 package=D/'complete113-v1/package';runtime=(package/(ROOT+'runtime.hepta')).read_bytes()
 need(pin(runtime)['bytes']==16428463 and pin(runtime)['sha256']=='dc48e98f983949d8e3a25a4d311a8bd6898a54bd5eef4664a7f963668610874f','whole new runtime')
 rows=[];count=0
 for p in sorted((package/(ROOT+'units')).glob('*.hepta')):
  raw=p.read_bytes();imports=set(x.decode()for x in re.findall(rb'^fn (\w+)\([^\n]* external\(\)$',raw,re.M));calls=re.findall(rb'"function":"([^"]+)"',raw)
  total=sum(c.decode()in imports for c in calls);rows.append({'unit':p.stem,'content':pin(raw),'imports':sorted(imports),'imported_call_occurrences':total});count+=total
 need(len(rows)==64,'whole64 actual call census')
 census={'schema':'heptatorch.nonleaf-seed.whole64-calls.v1','runtime':pin(runtime),'units':rows,'imported_call_occurrences':count,'source_only':True}
 put(out/'COMPLETE64_IMPORTED_CALL_CENSUS.json',enc(census))
 files=[]
 for sub in('controls','generated-v1'):
  files += [p for p in sorted((D/sub).iterdir())if p.is_file()]
 files += [D/'static-v1/REPORT.json',D/'static-v1/COMPLETE_ASSEMBLY_RELATION.json',D/'complete113-v1/REPORT.json',D/'complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',D/'complete113-v1/ENTRY.py',package/'PROFILE.json',package/(ROOT+'manifest.json'),package/(ROOT+'units/layernorm_interface_r46_v1.hepta'),out/'COMPLETE64_IMPORTED_CALL_CENSUS.json']
 need(len(files)==len(set(files)),'no duplicate originals')
 inputs=[]
 archive=out/'COMPLETE_SOURCE_ORIGINALS.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for p in files:
   old=phys(p);b=p.read_bytes();need(phys(p)==old,'stable original');name=p.relative_to(D).as_posix();z.writestr(name,b)
   inputs.append({'name':name,'path':str(p),'content':pin(b),'physical_decimal_strings':old})
 with zipfile.ZipFile(archive,'r')as z:
  need(z.testzip()is None and sorted(z.namelist())==sorted(x['name']for x in inputs),'all complete members and CRC')
  for row in inputs:
   p=Path(row['path']);b=z.read(row['name']);need(pin(b)==row['content']and p.read_bytes()==b and phys(p)==row['physical_decimal_strings'],'all bytes and original physical final')
 ab=archive.read_bytes();parts=[]
 for i in range(0,len(ab),24000):
  b=ab[i:i+24000];raw=enc({'schema':'heptatorch.exact-base64-carrier.v1','index':i//24000,'offset':i,'content':pin(b),'base64':base64.b64encode(b).decode()})
  p=out/('part-%03d.json'%(i//24000));put(p,raw);parts.append({'path':str(p),'content':pin(raw),'offset':i,'decoded_content':pin(b)})
 index={'schema':'heptatorch.nonleaf-seed.complete-source-custody.v1','originals':inputs,'archive':{'path':str(archive),'content':pin(ab),'physical_decimal_strings':phys(archive)},'parts':parts,'actual_full_crc_readback':True,'actual_full_original_final_readback':True,'imported_call_occurrences':count,'limits':{'CPU_seconds':30,'wall_seconds':45,'AS_bytes':268435456,'nice':19},'CPU_seconds':time.process_time()-start,'wall_seconds':time.monotonic()-wall}
 put(out/'INDEX.json',enc(index));need(index['CPU_seconds']<=30 and index['wall_seconds']<=45,'original capture resource limits')
 print(json.dumps({'status':'PASS_COMPLETE_SOURCE_ORIGINALS_CAPTURE','originals':len(inputs),'archive':pin(ab),'parts':len(parts),'index':pin(enc(index)),'imported_call_occurrences':count,'CPU_seconds':index['CPU_seconds'],'wall_seconds':index['wall_seconds']}),flush=True)
if __name__=='__main__':main()

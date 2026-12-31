#!/usr/bin/env python3
"""Freeze all original bytes of the first failed ScalarType CI execution."""
import argparse, base64, hashlib, json, stat, time, zipfile, zlib
from pathlib import Path,PurePosixPath
ZIP={'bytes':33326540,'sha256':'658003ebe2df1c32498a9907600bed0ba691885608c3ec48f0c90829a25fe443'}
LOG={'bytes':22702,'sha256':'07a1a016635b8459117957750a9a900af60def34941bb43e335a20b2412f8d45'}
PART_BYTES=1572864
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def version(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary exact original input')
    return {n:int(getattr(s,n))for n in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def put(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(raw)
    need(p.read_bytes()==raw,'whole create-only saved bytes')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--zip',type=Path,required=True);p.add_argument('--log',type=Path,required=True);p.add_argument('--parts',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(not a.parts.exists()and not a.output.exists(),'new complete archive capture');a.parts.mkdir(parents=True);a.output.mkdir(parents=True);started=time.monotonic();before=version(a.zip);logbefore=version(a.log)
    raw=a.log.read_bytes();need(pin(raw)==LOG,'whole original job log');put(a.output/'JOB.log',raw)
    h=hashlib.sha256();offset=0;parts=[]
    with a.zip.open('rb')as f:
        while True:
            raw=f.read(PART_BYTES)
            if not raw:break
            text=base64.b64encode(raw)+b'\n';need(base64.b64decode(text)==raw,'full binary transport inverse');h.update(raw);name='part-%03d.b64'%len(parts);put(a.parts/name,text)
            parts.append({'name':'parts/'+name,'path':str(a.parts/name),'offset':offset,'decoded':pin(raw),'base64_text':pin(text),'git_blob_sha':git(text)});offset+=len(raw)
    need({'bytes':offset,'sha256':h.hexdigest()}==ZIP,'complete exact original artifact SHA256')
    members=[];seen=set();expanded=0
    with zipfile.ZipFile(a.zip)as archive:
        for info in archive.infolist():
            path=PurePosixPath(info.filename);need(info.filename not in seen and not path.is_absolute()and '..'not in path.parts,'unique relative original ZIP member');seen.add(info.filename)
            sha=hashlib.sha256();gh=hashlib.sha1(b'blob '+str(info.file_size).encode()+b'\0');crc=0;size=0
            with archive.open(info)as stream:
                while True:
                    raw=stream.read(1048576)
                    if not raw:break
                    sha.update(raw);gh.update(raw);crc=zlib.crc32(raw,crc);size+=len(raw)
            need(size==info.file_size and crc==info.CRC,'entire member extent and CRC')
            members.append({'name':info.filename,'bytes':size,'sha256':sha.hexdigest(),'git_blob_sha':gh.hexdigest(),'crc32':crc,'compress_size':info.compress_size,'compress_type':info.compress_type,'external_attr':info.external_attr,'header_offset':info.header_offset});expanded+=size
        need(len(members)==166,'all original166 members')
        prefix='heptatorch-current110-scalartype-52932108998-1/';raw=archive.read(prefix+'stage/REPORT.json');failed=json.loads(raw)
        need(pin(raw)=={'bytes':1195,'sha256':'11e8c91ae8f0636099f9192ee5fbe2f2dc1af7b38dae1ca742b4f4fbbed8fb59'}and failed['status']=='FAIL'and failed['error'].endswith("NameError: name 'Decimal' is not defined\n")and 'native_executed'not in failed,'actual pre-observer missing-namespace failure')
        old=archive.read(prefix+'committed-controls/RUN_CI_SCALARTYPE.py');need(pin(old)=={'bytes':16338,'sha256':'b5d617598f3a8c76b11b84c5095131c43e3d83020c1e7a5291a0fdbb2e1b7de0'},'entire actually executed original launcher')
        put(a.output/'ACTUAL_EXECUTED_RUN_CI_SCALARTYPE.py',old)
    need(version(a.zip)==before and version(a.log)==logbefore,'all original input versions unchanged')
    census={'schema':'heptatorch.scalartype.first-ci-failure.full-member-census.v1','run_id':52932108998,'artifact_id':18317326649,'original_zip':ZIP,'members':members,'member_count':len(members),'expanded_bytes':expanded,'full_CRC_SHA256_GitSHA1_verified':True};put(a.output/'COMPLETE_CENSUS.json',enc(census))
    transport={'schema':'heptatorch.scalartype.first-ci-failure.full-artifact-transport.v1','run_id':52932108998,'job_id':163877230364,'artifact_id':18317326649,'head':'e62a4a7a26e5e5e7fb5f08bf2bb6a10de445a014','original_zip':ZIP,'original_job_log':LOG,'original_zip_before':before,'original_zip_after':version(a.zip),'job_log_before':logbefore,'job_log_after':version(a.log),'parts':parts,'part_count':len(parts),'complete_census':pin(enc(census)),'member_count':len(members),'expanded_bytes':expanded,'all_original_bytes_preserved':True,'native_executed_locally':False,'reference_executed_locally':False,'elapsed_seconds':time.monotonic()-started};put(a.output/'TRANSPORT.json',enc(transport))
    print(json.dumps({'status':'PASS_COMPLETE_ORIGINAL_FAILURE_ARCHIVE','parts':len(parts),'members':len(members),'expanded_bytes':expanded,'elapsed_seconds':transport['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()

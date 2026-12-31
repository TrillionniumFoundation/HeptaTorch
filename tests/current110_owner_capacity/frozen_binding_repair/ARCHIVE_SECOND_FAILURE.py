#!/usr/bin/env python3
"""Preserve every original byte and member of the second failed capacity CI run."""
import argparse, base64, hashlib, json, stat, time, zipfile, zlib
from pathlib import Path, PurePosixPath
ZIP_PIN={'bytes':42017820,'sha256':'ef844b2d72c3118012fda623f6f246af9768c103c02d920685e17a6ff6bf3971'}
LOG_PIN={'bytes':87364,'sha256':'31d3f26195e15b92d15122967e397e18a1111a776c70d560420c8475868ddca3'}
PART_BYTES=1572864
STAGES=('copy112','fixed208','original3043-matching','original3043-canonical')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def version(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink(),'ordinary original file')
    return {k:int(getattr(s,k))for k in ('st_dev','st_ino','st_size','st_mode','st_uid','st_gid','st_nlink','st_mtime_ns','st_ctime_ns')}
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
    need(path.read_bytes()==raw,'complete create-only output readback')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--zip',type=Path,required=True);p.add_argument('--log',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(not a.output.exists()and not a.output.is_symlink(),'fresh archive output');a.output.mkdir(parents=True)
    t=time.monotonic();before=version(a.zip);log_before=version(a.log);log=a.log.read_bytes();need(pin(log)==LOG_PIN,'entire original job log');save(a.output/'JOB.log',log)
    parts=[];offset=0;h=hashlib.sha256()
    with a.zip.open('rb')as f:
        while True:
            raw=f.read(PART_BYTES)
            if not raw:break
            h.update(raw);encoded=base64.b64encode(raw)+b'\n';need(base64.b64decode(encoded,validate=False)==raw,'full binary encoding roundtrip')
            name='parts/part-%03d.b64'%len(parts);save(a.output/name,encoded)
            parts.append({'name':name,'offset':offset,'decoded':pin(raw),'base64_text':pin(encoded),'base64_text_git_blob_sha1':git(encoded)});offset+=len(raw)
    need({'bytes':offset,'sha256':h.hexdigest()}==ZIP_PIN,'complete original ZIP SHA256')
    names=set();members=[];total=0;fixtures={}
    with zipfile.ZipFile(a.zip)as z:
        for info in z.infolist():
            path=PurePosixPath(info.filename);need(info.filename not in names and not path.is_absolute()and '..'not in path.parts,'unique safe member name');names.add(info.filename)
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(info.file_size).encode()+b'\0');crc=0;size=0
            with z.open(info)as f:
                while True:
                    raw=f.read(1048576)
                    if not raw:break
                    h.update(raw);g.update(raw);crc=zlib.crc32(raw,crc);size+=len(raw)
            need(size==info.file_size and crc==info.CRC,'whole member length and CRC32')
            members.append({'name':info.filename,'bytes':size,'crc32':crc,'sha256':h.hexdigest(),'git_blob_sha1':g.hexdigest(),'compress_size':info.compress_size,'compress_type':info.compress_type,'external_attr':info.external_attr,'header_offset':info.header_offset});total+=size
        need(len(members)==2784 and total==239126248,'entire original 2784-member artifact')
        for stage in STAGES:
            name=stage+'/REPORT.json';raw=z.read(name);q=json.loads(raw)
            need(q['stage']==stage and q['status']=='FAIL'and 'process'not in q,'observed original pre-observer failure')
            need(isinstance(q['error'],str)and '\nValueError: whole input digest differs:'in q['error'],'observed original exact read refusal')
            save(a.output/'fixtures'/name,raw);fixtures[name]=dict(pin(raw),git_blob_sha1=git(raw),error=q['error'])
    need(version(a.zip)==before and version(a.log)==log_before,'complete input versions unchanged')
    census={'schema':'heptatorch.owner-capacity.second-failure.complete-member-census.v1','original_zip':ZIP_PIN,'member_count':len(members),'expanded_bytes':total,'members':members,'full_CRC_SHA256_GitSHA1_verified':True};save(a.output/'COMPLETE_CENSUS.json',enc(census))
    manifest={'schema':'heptatorch.owner-capacity.second-failure.full-artifact-transport.v1','run_id':52923403625,'artifact_id':18313567821,'head':'9caf7d8ddfa96e18ae3fb9daf349b9d4138d2c70','original_zip':ZIP_PIN,'original_job_log':LOG_PIN,'original_zip_version_before':before,'original_zip_version_after':version(a.zip),'original_job_log_version_before':log_before,'original_job_log_version_after':version(a.log),'parts':parts,'part_count':len(parts),'census':pin(enc(census)),'member_count':len(members),'expanded_bytes':total,'failure_fixtures':fixtures,'all_original_bytes_preserved':True,'native_executed':False,'systemd_executed':False,'elapsed_seconds':time.monotonic()-t};save(a.output/'TRANSPORT.json',enc(manifest))
    print(json.dumps({'status':'PASS_COMPLETE_SECOND_FAILURE_ARCHIVE','parts':len(parts),'members':len(members),'expanded_bytes':total,'elapsed_seconds':manifest['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()

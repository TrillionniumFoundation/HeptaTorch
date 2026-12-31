#!/usr/bin/env python3
"""Capture a connector-provided whole official artifact; never executes its files."""
import argparse,hashlib,json,os,stat,time,traceback,urllib.parse,urllib.request,zipfile
from pathlib import Path,PurePosixPath
SIZE=45947465
SHA='ccda71f01115d67b6651c8bf1076759a1b7284a82dfca644d54f2e12642e26a1'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole file inverse')
def js(p,v):write(p,(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode());return pin(p.read_bytes())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--url',required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(not a.output.exists(),'fresh connector custody output');a.output.mkdir(parents=True);out=a.output;start=time.monotonic();error=None;result={}
 try:
  u=urllib.parse.urlsplit(a.url);need(u.scheme=='https'and u.hostname=='sdmntpreastus3.oaiusercontent.com'and not u.username and not u.password,'actual connector artifact host')
  jobs=json.loads((a.inputs/'JOBS_CONNECTOR.json').read_bytes());arts=json.loads((a.inputs/'ARTIFACTS_CONNECTOR.json').read_bytes());j=jobs['structuredContent']['jobs'];art=arts['structuredContent']['artifacts'];need(len(j)==len(art)==1 and j[0]['id']==164103345183 and j[0]['run_id']==52999943024 and j[0]['conclusion']=='success'and all(s['status']=='completed'and s['conclusion']=='success'for s in j[0]['steps']),'whole actual connector job and steps')
  ar=art[0];need(ar['id']==18348091979 and ar['size_in_bytes']==SIZE and ar['digest']=='sha256:'+SHA and ar['expired']is False and ar['workflow_run']['id']==52999943024 and ar['workflow_run']['head_sha']=='4778fa6cf7824f590f6e408d95bbc434dc0d2be6','whole official artifact size/SHA/run/head identity')
  metadata={}
  for name in ('JOBS_CONNECTOR.json','ARTIFACTS_CONNECTOR.json','COMPLETE_SOURCE_JOB.log'):
   b=(a.inputs/name).read_bytes();write(out/name,b);metadata[name]=pin(b)
  count=0;digest=hashlib.sha256();path=out/'COMPLETE_SOURCE_RUN.zip'
  with urllib.request.urlopen(a.url,timeout=60)as r,path.open('xb')as f:
   need(r.status==200,'complete connector archive response')
   while True:
    block=r.read(1048576)
    if not block:break
    count+=len(block);need(count<=SIZE,'official archive byte bound');digest.update(block);f.write(block)
   f.flush();os.fsync(f.fileno())
  need(count==SIZE and digest.hexdigest()==SHA and pin(path.read_bytes())=={'bytes':SIZE,'sha256':SHA},'whole official archive EOF/SHA readback')
  rows=[];names=set();decoded=0;root=out/'artifact';root.mkdir()
  with zipfile.ZipFile(path)as z:
   for info in z.infolist():
    name=PurePosixPath(info.filename);need(info.filename==str(name)and not name.is_absolute()and'..'not in name.parts and'\\'not in info.filename and not info.is_dir()and not stat.S_ISLNK(info.external_attr>>16)and info.filename not in names,'all unique ordinary canonical original members')
    names.add(info.filename);decoded+=info.file_size;need(decoded<=2147483648,'complete decoded bound');b=z.read(info);need(len(b)==info.file_size,'complete member CRC and EOF');write(root/name,b);s=(root/name).stat();rows.append({'path':info.filename,**pin(b),'git_blob_sha':git(b),'CRC32':info.CRC,'compressed_bytes':info.compress_size,'current_readback_physical':[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]})
  cp=js(out/'CENSUS.json',{'archive':{'bytes':SIZE,'sha256':SHA},'member_count':len(rows),'decoded_bytes':decoded,'members':rows,'all_member_CRC_SHA256_GitSHA_EOF_checked':True})
  binding={'schema':'heptatorch.scalar-result.actual-runtime-artifact-binding.v1','run_id':52999943024,'job_id':164103345183,'run_attempt':1,'head':'4778fa6cf7824f590f6e408d95bbc434dc0d2be6','artifact_id':18348091979,'artifact_name':ar['name'],'official_artifact':ar,'archive':{'bytes':SIZE,'sha256':SHA},'census':cp,'complete_job_log':metadata['COMPLETE_SOURCE_JOB.log'],'metadata_files':metadata,'all_archive_members_full_read':True,'physical_versions_are_current_readback_only':True,'native_executed':False,'capture_route':'complete GitHub connector metadata and connector-hosted original ZIP; connector-decoded whole job log UTF8','source_run_API_body_not_captured_by_this_controller':True}
  bp=js(out/'ACTUAL_RUN_BINDING.json',binding);result={'binding':bp,'archive':binding['archive'],'members':len(rows),'decoded_bytes':decoded,'connector_url_host':u.hostname,'connector_url_sha256':hashlib.sha256(a.url.encode()).hexdigest()}
 except BaseException:error=traceback.format_exc()
 report={'schema':'heptatorch.scalar-result.connector-complete-runtime-capture.v1','status':'FAIL_COMPLETE_CONNECTOR_RUNTIME_CUSTODY'if error else'PASS_COMPLETE_CONNECTOR_RUNTIME_CUSTODY','error':error,'result':result,'elapsed_seconds':time.monotonic()-start,'native_executed':False,'Torch_executed':False,'runtime_qualified':False,'signed_storage_URL_saved':False}
 js(out/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=='__main__':raise SystemExit(main())

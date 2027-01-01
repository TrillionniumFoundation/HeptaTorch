#!/usr/bin/env python3
"""Copy one pinned Actions ZIP to immutable Git blobs. Never execute members or write refs."""
import argparse,base64,concurrent.futures,hashlib,json,os,re,resource,signal,stat,time
import urllib.error,urllib.parse,urllib.request,zipfile,zlib
from pathlib import Path,PurePosixPath
REPO="TrillionniumFoundation/HeptaTorch"
API="https://api.github.com/repos/"+REPO
CHUNK=393216
LIMITS=dict(CPU_seconds=60,alarm_seconds=180,AS_bytes=536870912,nice=19)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"whole written output")
 return pin(b)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--config",type=Path,required=True);ap.add_argument("--config-sha256",required=True)
 ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 start,cpu=time.monotonic(),time.process_time();token=None
 report=dict(schema="heptatorch.fixed-ci-artifact-blob-custody.result.v1",status="FAIL",native_executed=False,members_executed=False,refs_written=False,retry_count=0,parts=[],limits=LIMITS)
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.nice(max(0,19-os.nice(0)))
  def expired(*unused):raise TimeoutError("fixed transport alarm expired")
  signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,180)
  raw=a.config.read_bytes();program=Path(__file__).read_bytes()
  need(pin(raw)["sha256"]==a.config_sha256,"fixed complete config");q=json.loads(raw)
  need(q["schema"]=="heptatorch.fixed-ci-artifact-blob-custody.request.v1"and q["repository"]==REPO and q["limits"]==LIMITS,"fixed schema repository and limits")
  need(type(q["artifact_id"])is int and q["artifact_id"]>0,"artifact id")
  need(type(q["archive_bytes"])is int and 0<q["archive_bytes"]<=134217728 and re.fullmatch("[0-9a-f]{64}",q["archive_sha256"]),"bounded archive identity")
  need(os.environ.get("GITHUB_REPOSITORY")==REPO and os.environ.get("GITHUB_EVENT_NAME")=="push"and os.environ.get("GITHUB_RUN_ATTEMPT")=="1","one original main-push attempt")
  token=os.environ.pop("GH_CUSTODY_TOKEN");need(bool(token),"existing scoped token")
  artifact="/actions/artifacts/"+str(q["artifact_id"]);run="/actions/runs/"+str(q["original_run_id"])
  def request(path,method="GET",data=None,redirect=True):
   allowed=(method=="POST"and path=="/git/blobs")or(method=="GET"and path in(artifact,artifact+"/zip",run))or(method=="GET"and re.fullmatch("/git/blobs/[0-9a-f]{40}",path))
   need(allowed,"only fixed artifact reads and immutable blob API")
   headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"HeptaTorch-fixed-artifact-custody"}
   body=None if data is None else json.dumps(data,separators=(",",":")).encode()
   if body is not None:headers["Content-Type"]="application/json"
   req=urllib.request.Request(API+path,data=body,headers=headers,method=method)
   opener=urllib.request.build_opener()if redirect else urllib.request.build_opener(NoRedirect())
   return opener.open(req,timeout=20)
  def api(path,method="GET",value=None):
   with request(path,method,value)as response:
    b=response.read(4194305);need(len(b)<=4194304,"bounded complete API response")
   return b,json.loads(b)
  def create_blob(b):
   want=pin(b);_,created=api("/git/blobs","POST",dict(encoding="base64",content=base64.b64encode(b).decode()))
   need(created.get("sha")==want["git_blob_sha"],"actual created Git identity")
   _,actual=api("/git/blobs/"+want["git_blob_sha"])
   need(actual.get("sha")==want["git_blob_sha"]and actual.get("encoding")=="base64","whole Git response")
   encoded="".join(actual["content"].split());decoded=base64.b64decode(encoded,validate=True)
   need(base64.b64encode(decoded).decode()==encoded and decoded==b,"complete canonical base64 and Git body")
   return dict(**want,whole_Git_readback_equal=True)
  metadata_raw,metadata=api(artifact);run_raw,original=api(run)
  need(metadata["id"]==q["artifact_id"]and metadata["size_in_bytes"]==q["archive_bytes"]and metadata["digest"]=="sha256:"+q["archive_sha256"]and metadata["expired"]is False,"fixed original artifact")
  need(original["id"]==q["original_run_id"]and original["head_sha"]==q["original_head"]and original["run_attempt"]==q["original_attempt"]and original["status"]=="completed"and original["conclusion"]==q["original_conclusion"],"fixed original completed run")
  need(metadata.get("workflow_run",{}).get("id")==q["original_run_id"],"artifact original run join")
  put(a.output/"ORIGINAL_ARTIFACT_API.json",metadata_raw);put(a.output/"ORIGINAL_RUN_API.json",run_raw);put(a.output/"REQUEST.json",raw)
  archive_path=a.output/"ORIGINAL_ARTIFACT.zip"
  try:response=request(artifact+"/zip",redirect=False)
  except urllib.error.HTTPError as e:
   need(e.code in(301,302,303,307,308),"artifact transfer redirect")
   location=e.headers.get("Location","");url=urllib.parse.urlsplit(location)
   need(url.scheme=="https"and url.hostname and not url.username and not url.password,"API-issued HTTPS transfer")
   e.close()
   # Never send the repository credential to the transfer host.
   response=urllib.request.urlopen(urllib.request.Request(location,headers={"User-Agent":"HeptaTorch-fixed-artifact-custody"}),timeout=30);location=None
  sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(q["archive_bytes"]).encode()+b"\0");size=0
  with response,archive_path.open("xb")as f:
   while True:
    b=response.read(min(1048576,q["archive_bytes"]-size+1))
    if not b:break
    size+=len(b);need(size<=q["archive_bytes"],"exact ZIP extent");need(f.write(b)==len(b),"whole ZIP write");sha.update(b);git.update(b)
  need(size==q["archive_bytes"]and sha.hexdigest()==q["archive_sha256"],"whole original ZIP SHA and EOF")
  archive_pin=dict(bytes=size,sha256=sha.hexdigest(),git_blob_sha=git.hexdigest())
  members=[];expanded=0
  with zipfile.ZipFile(archive_path)as archive:
   entries=archive.infolist();need(0<len(entries)<=10000,"bounded member population")
   need(len({x.filename for x in entries})==len(entries),"distinct original members")
   for entry in entries:
    path=PurePosixPath(entry.filename)
    need(not path.is_absolute()and "\\"not in entry.filename and all(x not in("",".","..")for x in path.parts),"normalized member path")
    need(0<=entry.file_size<=134217728,"bounded member extent");expanded+=entry.file_size;need(expanded<=536870912,"bounded complete expansion")
    mode=(entry.external_attr>>16)&65535;need(stat.S_IFMT(mode)in(0,stat.S_IFREG,stat.S_IFDIR),"ordinary ZIP member")
    h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(entry.file_size).encode()+b"\0");n=0;crc=0
    with archive.open(entry)as member:
     while True:
      b=member.read(1048576)
      if not b:break
      n+=len(b);need(n<=entry.file_size,"member extent");h.update(b);g.update(b);crc=zlib.crc32(b,crc)
    need(n==entry.file_size and(crc&0xffffffff)==entry.CRC,"all original member CRC SHA and EOF")
    members.append(dict(path=entry.filename,directory=entry.is_dir(),bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest(),crc32=entry.CRC,compressed_bytes=entry.compress_size,mode=mode))
  count=(size+CHUNK-1)//CHUNK
  def part(i):
   offset=i*CHUNK
   with archive_path.open("rb")as f:f.seek(offset);b=f.read(min(CHUNK,size-offset))
   body=enc(dict(schema="heptatorch.fixed-ci-artifact.part.v1",archive=archive_pin,index=i,offset=offset,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),encoding="base64",data=base64.b64encode(b).decode()))
   name="parts/part-%04d.json"%i;put(a.output/name,body)
   return dict(path=name,index=i,offset=offset,decoded_bytes=len(b),**create_blob(body))
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(part,i)for i in range(count)]
   for future in concurrent.futures.as_completed(futures):report["parts"].append(future.result())
  report["parts"].sort(key=lambda x:x["index"])
  need(len(report["parts"])==count and sum(x["decoded_bytes"]for x in report["parts"])==size,"all whole ZIP parts")
  need(a.config.read_bytes()==raw and Path(__file__).read_bytes()==program,"whole program and config unchanged")
  index=dict(schema="heptatorch.fixed-ci-artifact.complete-index.v1",status="COMPLETE_ORIGINAL_ZIP_AND_ALL_MEMBERS_IN_IMMUTABLE_GIT_BLOBS",original_run_id=q["original_run_id"],original_attempt=q["original_attempt"],original_head=q["original_head"],original_conclusion=q["original_conclusion"],artifact_id=q["artifact_id"],archive=archive_pin,member_count=len(members),expanded_bytes=expanded,members=members,parts=report["parts"],config=pin(raw),program=pin(program),original_artifact_API=create_blob(metadata_raw),original_run_API=create_blob(run_raw),new_execution=dict(run_id=os.environ["GITHUB_RUN_ID"],attempt=os.environ["GITHUB_RUN_ATTEMPT"],head=os.environ["GITHUB_SHA"]),native_executed=False,members_executed=False,refs_written=False,original_reports_reencoded=False,original_execution_retried=False)
  body=enc(index);put(a.output/"COMPLETE_INDEX.json",body);report["index"]=create_blob(body)
  report.update(archive=archive_pin,member_count=len(members),expanded_bytes=expanded,status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_IMMUTABLE_GIT_READBACK")
 except BaseException as e:
  # Transfer URLs, headers, credentials and response bodies are never serialized.
  report["failure"]=dict(type=type(e).__name__,HTTP_status=getattr(e,"code",None),message=str(e)if type(e)in(AssertionError,TimeoutError)else None)
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);token=None
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  report["observed_original_transport_bounds"]=(report["CPU_seconds"]<=60 and report["wall_seconds"]<=180 and report["configured_CPU"]==[60,60]and report["configured_AS"]==[536870912,536870912]and report["nice"]==19)
  if not report["observed_original_transport_bounds"]:report["semantic_status_before_resource_check"]=report["status"];report["status"]="FAIL_OBSERVED_TRANSPORT_RESOURCE_BOUND"
  put(a.output/"REPORT.json",enc(report))
  print(json.dumps({k:report.get(k)for k in("status","index","archive","member_count","expanded_bytes","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_IMMUTABLE_GIT_READBACK"else 1
if __name__=="__main__":raise SystemExit(main())

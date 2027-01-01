#!/usr/bin/env python3
"""Download one authorized original GitHub artifact with no credential forwarding to its signed carrier."""
import argparse,hashlib,json,os,stat,time,urllib.request,urllib.error,urllib.parse
from pathlib import Path
EXPECTED={"bytes":53866778,"sha256":"344070d0ce3ae5eef946a8dbe82b979fc4f8ae78d4704818948244dfb38954bf"}
API="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/18382311829/zip"
def need(x,m):
 if not x:raise ValueError(m)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 out=Path(os.path.abspath(a.output));need(not out.exists()and not any(x.is_symlink()for x in(out,*out.parents)),"fresh ordinary archive root");out.mkdir(parents=True)
 start=time.monotonic();report={"schema":"heptatorch.fixed-artifact18382311829-download.v1","status":"FAIL","artifact_id":18382311829,"expected":EXPECTED,"authorization_forwarded_to_carrier":False,"signed_URL_logged":False}
 try:
  token=os.environ.get("GH_TOKEN");need(type(token)is str and bool(token),"authorized Actions read token")
  q=urllib.request.Request(API,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"HeptaTorch-complete-fixed-artifact-reader"})
  try:urllib.request.build_opener(NoRedirect).open(q,timeout=60)
  except urllib.error.HTTPError as e:
   need(e.code==302,"original artifact API must return one authorized redirect");location=e.headers.get("Location");e.close()
  else:raise ValueError("missing original signed artifact carrier redirect")
  u=urllib.parse.urlsplit(location);need(u.scheme=="https"and u.hostname and not u.username and not u.password and not u.fragment,"ordinary HTTPS signed artifact carrier")
  need(u.hostname!="api.github.com","carrier is distinct from authenticated API")
  partial=out/"ORIGINAL_ARTIFACT.zip.partial";count=0;sha=hashlib.sha256()
  # This new Request has no Authorization, cookie or API token header.
  with urllib.request.urlopen(urllib.request.Request(location,headers={"User-Agent":"HeptaTorch-complete-fixed-artifact-reader"}),timeout=60)as response,partial.open("xb")as stream:
   need(response.status==200,"complete artifact carrier response")
   while True:
    need(time.monotonic()-start<=300,"fixed download deadline")
    b=response.read(65536)
    if not b:break
    count+=len(b);need(count<=EXPECTED["bytes"],"whole original ZIP byte bound");sha.update(b);need(stream.write(b)==len(b),"all original ZIP bytes stored")
   stream.flush();os.fsync(stream.fileno())
  observed={"bytes":count,"sha256":sha.hexdigest()};need(observed==EXPECTED,"whole downloaded original ZIP SHA and EOF")
  before=partial.stat();digest=hashlib.sha256();total=0
  with partial.open("rb")as stream:
   for b in iter(lambda:stream.read(65536),b""):digest.update(b);total+=len(b)
  after=partial.stat();need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)and stat.S_ISREG(after.st_mode)and after.st_nlink==1,"same complete original carrier entity")
  need({"bytes":total,"sha256":digest.hexdigest()}==EXPECTED,"whole stored original ZIP readback")
  path=out/"ORIGINAL_ARTIFACT.zip";partial.rename(path)
  report.update(status="PASS_COMPLETE_FIXED_ORIGINAL_ARTIFACT_DOWNLOAD",archive=str(path),whole_stored_EOF=True,complete_new_entity={k:getattr(after,"st_"+k)for k in("dev","ino","mode","uid","gid","nlink","size","mtime_ns","ctime_ns")})
 except BaseException as e:
  # Do not retain token-bearing request objects, redirect URLs or urllib tracebacks.
  report["exception_type"]=type(e).__name__
  if isinstance(e,urllib.error.HTTPError):report["HTTP_status"]=e.code
 report["elapsed_seconds"]=time.monotonic()-start
 with(out/"REPORT.json").open("x")as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write("\n");stream.flush();os.fsync(stream.fileno())
 print(json.dumps(report,sort_keys=True),flush=True);return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

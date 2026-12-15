import concurrent.futures,hashlib,http.client,json,os,subprocess,sys,time,urllib.request
from pathlib import Path
data=json.load(sys.stdin)
root=Path("/data/heptatorch-1b03-combined220-evidence-v1/github-publication-readback-v3")
root.mkdir(parents=True,exist_ok=False)
(root/"range-downloads").mkdir()
(root/"request-input.json").write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
base="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+data["commit"]+"/"+data["folder"]+"/"
def identity(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def save(path,raw):
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==raw
downloads=[]
for name,expected in data["expected_text"].items():
 with urllib.request.urlopen(urllib.request.Request(base+name,headers={"Accept-Encoding":"identity"}),timeout=60) as response:
  assert response.status==200
  raw=response.read()
 assert raw==expected.encode(),"whole exact published producer"
 save(root/name,raw)
 downloads.append({"name":name,"url":base+name,**identity(raw)})
segments=[]
for part in data["manifest"]["parts"]:
 for index,start in enumerate(range(0,part["bytes"],524288)):
  segments.append({"part":part["index"],"index":index,"name":part["name"],"start":start,"end":min(start+524288,part["bytes"])-1,"total":part["bytes"]})
def fetch_segment(segment):
 stem="part-%03d-range-%03d"%(segment["part"],segment["index"])
 history=[]
 for attempt in range(1,4):
  raw=b"";response_info={};started=time.time_ns()
  try:
   requested="bytes=%d-%d"%(segment["start"],segment["end"])
   request=urllib.request.Request(base+segment["name"],headers={"Range":requested,"Accept-Encoding":"identity"})
   with urllib.request.urlopen(request,timeout=90) as response:
    response_info={"status":response.status,"content_range":response.headers.get("Content-Range"),
     "content_length":response.headers.get("Content-Length"),"etag":response.headers.get("ETag")}
    assert response.status==206,"server must honor exact bounded byte range"
    assert response_info["content_range"]=="bytes %d-%d/%d"%(segment["start"],segment["end"],segment["total"])
    raw=response.read()
   assert len(raw)==segment["end"]-segment["start"]+1,"entire published range"
   save(root/"range-downloads"/(stem+".bin"),raw)
   success={"attempt":attempt,"started_unix_ns":started,"completed_unix_ns":time.time_ns(),
    "request_range":requested,"response":response_info,"complete":True,**identity(raw)}
   history.append(success)
   result={**segment,"url":base+segment["name"],"history":history,"path":str(root/"range-downloads"/(stem+".bin"))}
   save(root/"range-downloads"/(stem+".json"),(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
   return result
  except Exception as error:
   if isinstance(error,http.client.IncompleteRead):raw=error.partial
   failure={"attempt":attempt,"started_unix_ns":started,"completed_unix_ns":time.time_ns(),
    "response":response_info,"complete":False,"exception_type":type(error).__name__,"exception":str(error),**identity(raw)}
   history.append(failure)
   prefix=root/"range-downloads"/(stem+".failed-attempt-%d"%attempt)
   save(Path(str(prefix)+".bin"),raw)
   save(Path(str(prefix)+".json"),(json.dumps(failure,sort_keys=True,indent=2)+"\n").encode())
   if attempt==3:raise
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 receipts=list(pool.map(fetch_segment,segments))
for part in data["manifest"]["parts"]:
 selected=sorted((r for r in receipts if r["part"]==part["index"]),key=lambda x:x["index"])
 assert [r["start"] for r in selected]==list(range(0,part["bytes"],524288))
 raw=b"".join(Path(r["path"]).read_bytes() for r in selected)
 assert len(raw)==part["bytes"] and hashlib.sha256(raw).hexdigest()==part["sha256"],"whole exact published fragment"
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==part["git_blob_sha1"]
 save(root/part["name"],raw)
 downloads.append({"name":part["name"],"url":base+part["name"],**identity(raw),"range_count":len(selected),"git_blob_sha1":part["git_blob_sha1"]})
command=[sys.executable,"-I","-S","-B",str(root/"reassemble.py"),"--directory",str(root),"--output",str(root/data["manifest"]["archive_name"])]
with (root/"reassemble.stdout").open("xb") as out,(root/"reassemble.stderr").open("xb") as err:
 run=subprocess.run(command,stdout=out,stderr=err,check=False,timeout=60)
assert run.returncode==0,"actual published reassembly helper failed"
observer=json.loads((root/"reassemble.stdout").read_bytes())
assert observer["status"]=="PASS_EXACT_ORIGINAL_ARCHIVE_REASSEMBLY"
assert (root/"reassemble.stderr").read_bytes()==b""
whole=(root/data["manifest"]["archive_name"]).read_bytes()
assert len(whole)==data["manifest"]["bytes"] and hashlib.sha256(whole).hexdigest()==data["manifest"]["sha256"]
original=Path("/data/heptatorch-1b03-combined220-evidence-v1/complete2043-desktop-builds-and-raw.tar.xz")
assert original.read_bytes()==whole
ranges_raw=(json.dumps(receipts,sort_keys=True,indent=2)+"\n").encode()
save(root/"all-range-receipts.json",ranges_raw)
report={"schema":"heptatorch.combined2043.actual-github-archive-readback.v2",
 "status":"PASS_ALL_PUBLISHED_FRAGMENTS_AND_ACTUAL_REASSEMBLY_MATCH_ORIGINAL_ARCHIVE",
 "commit":data["commit"],"repository_directory":data["folder"],"downloads":downloads,
 "archive":{**identity(whole),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(whole)).encode()+b"\0"+whole).hexdigest()},
 "all_range_receipts":identity(ranges_raw),"ranges":len(receipts),
 "failed_transport_attempts_retained":sum(sum(not a["complete"] for a in r["history"]) for r in receipts),
 "reassemble_argv":command,"reassemble_returncode":run.returncode,"reassemble_report":observer,
 "matches_original_desktop_archive_byte_for_byte":True,"all_published_producer_bytes_match_authored_source":True,
 "all4681_original_archive_members_previously_fully_rehashed":True,
 "prior_v1_publication_request":"retired_unobserved; history remains unknown; original launch fenced",
 "prior_v2_publication_request":"authoritative failed exit1, complete IncompleteRead exception retained",
 "whole_five_entry_matrix_qualified":False,"runtime_reexecuted":False,"full_pytorch_rewrite_complete":False}
report_raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
save(root/"report.json",report_raw)
print(json.dumps({"status":report["status"],"report_path":str(root/"report.json"),"report":identity(report_raw),
 "archive":report["archive"],"ranges":len(receipts),"failed_transport_attempts_retained":report["failed_transport_attempts_retained"],
 "whole_five_entry_matrix_qualified":False,"runtime_reexecuted":False},sort_keys=True),flush=True)

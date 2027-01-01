"""Read every completed3d4 application stream, then preserve full original bytes."""
import argparse,base64,hashlib,json,os,stat,struct,time,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/fixed-parameters-on9177-v1/application-regression-v1")
IMAGE={"bytes":16769024,"sha256":"7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a"}
REPORTS={"overlap12":(142049,"122dc1f460f892a9fa6047be6651938ee001521ddbcbb9282c211dfe28296155"),"native48":(158694,"966a062901797301161d5593760b386118f9136aa3e4235bc5e3c74958974bd9")}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def content(b):return{k:pin(b)[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 p=Path(p);assert not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
 if w is not None:assert(len(b),hashlib.sha256(b).hexdigest())==w
 return b,fields(a)
def frames(raw,magic):
 rows=[];at=0
 while at<len(raw):
  assert at+16<=len(raw)
  m,n=struct.unpack_from("<8sQ",raw,at);assert m==magic and at+16+n<=len(raw)
  rows.append(raw[at+16:at+16+n]);at+=16+n
 assert at==len(raw)
 return rows
def trace(path):
 assert {p.name for p in path.iterdir()}=={"frames.jsonl","requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-responses.bin","transport.json"}
 blobs={p.name:read(p)[0]for p in path.iterdir()}
 t=json.loads(blobs["transport.json"]);events=[json.loads(s)for s in blobs["frames.jsonl"].splitlines()]
 requests=frames(blobs["requests.frames.bin"],b"HTOWNR01");responses=frames(blobs["responses.frames.bin"],b"HTOWNS01")
 assert len(requests)==len(responses)==len(events)==t["attempted_frames"]==t["completed_frames"]
 assert t["process_stopped"]is True and t["clean_eof"]is True and t["exit_code"]==0 and t["cleanup_errors"]==[] and t["error"]is None
 assert t["automatic_request_retry"]is False and t["binary_before"]==IMAGE==t["binary_after"]
 for n in("frames.jsonl","requests.frames.bin","responses.frames.bin"):assert content(blobs[n])==t[n]
 assert blobs["stderr.bin"]==blobs["stdout-after-responses.bin"]==b""
 assert content(blobs["stderr.bin"])==t["stderr"]and content(blobs["stdout-after-responses.bin"])==t["stdout_after_responses"]
 v4=0;semantic_statuses={}
 for i,(q,r,e)in enumerate(zip(requests,responses,events)):
  assert type(e["frame"])is int and e["frame"]==i+1 and content(struct.pack("<8sQ",b"HTOWNR01",len(q))+q)==e["request"]and content(struct.pack("<8sQ",b"HTOWNS01",len(r))+r)==e["response"]
  assert len(q)>=32 and len(r)>=32 and struct.unpack_from("<Q",r,24)[0]==e["status"]
  count=struct.unpack_from("<Q",q,8)[0];assert count<=(len(q)-32)//64
  for k in range(count):
   op,version=struct.unpack_from("<2Q",q,32+64*k)
   if op==61130 and version==4:
    v4+=1;assert count==1 and len(q)==144 and len(r)==80
    status=struct.unpack_from("<Q",r,72)[0];semantic_statuses[str(status)]=semantic_statuses.get(str(status),0)+1
 return{"path":str(path),"frames":len(events),"version4_frames":v4,"version4_semantic_statuses":semantic_statuses,
        "complete_original_streams":{n:pin(b)for n,b in sorted(blobs.items())},
        "all_pair_hashes_and_outer_EOF":True,"native_process_reaped":True}
def main():
 start=time.monotonic();out=ROOT/"complete-application-capsule-v2";out.mkdir(parents=True,exist_ok=False)
 actuals={};inputs={};cohorts=[]
 for role,count in(("overlap12",12),("native48",48)):
  d=ROOT/("actual-"+role+"-v1");rr,_=read(d/"result/REPORT.json",REPORTS[role]);r=json.loads(rr)
  want="PASS_ALL12_REAL_NATIVE_AND_TORCH_OVERLAP_WRITE_ORDER"if role=="overlap12"else"PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES"
  assert r["status"]==want and r["completed_cases"]==count and len(r["cases"])==count
  traw,_=read(d/"TERMINAL.json");t=json.loads(traw);qraw,_=read(d/"REQUEST.json");q=json.loads(qraw)
  assert content(qraw)==t["request"]and qraw==read(ROOT/"requests"/(role+".json"))[0]
  assert t["started"]is True and t["retry_count"]==0 and t["exit_code"]==0 and t["child_reaped"]is True and t["process_group_gone"]is True
  assert t["stdout_eof"]is True and t["stderr_eof"]is True and t["timed_out"]is False and "supervisor_error"not in t
  assert t["actual_child_CPU_within_original_bound"]is True and 0<=t["actual_child_CPU_seconds"]<=90 and 0<=t["elapsed_seconds"]<=150
  assert q["limits"]=={"AS_bytes":2147483648,"CPU_seconds":90,"aggregate_cgroup_enforced":False,"alarm_seconds":120,"nice":19,"outer_seconds":150}
  if role=="overlap12":
   assert r["mismatches"]==[]and r["site_before"]==r["site_after"]and r["reference"]=={"torch":"2.15.0+cpu","git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","capability":"AVX2","threads":1}
  for n in("stdout.original.log","stderr.original.log"):assert content(read(d/n)[0])==t[n]
  assert read(d/"stderr.original.log")[0]==b""
  cases=[]
  for row in r["cases"]:
   assert row["status"]=="PASS";cases.append(trace(d/"result"/("case-%02d"%row["case"])))
  assert {p.name for p in(d/"result").glob("case-*")}=={"case-%02d"%row["case"]for row in r["cases"]}
  total=sum(x["frames"]for x in cases);v4=sum(x["version4_frames"]for x in cases)
  if role=="native48":assert total==r["frames"]==5464 and v4==r["version4_frames"]==88
  cohorts.append({"role":role,"case_count":count,"frames":total,"version4_frames":v4,"traces":cases,
   "report":pin(rr),"terminal":pin(traw),"request":pin(qraw),"actual_child_CPU_seconds":t["actual_child_CPU_seconds"],"wall_seconds":t["elapsed_seconds"]})
  for p in d.rglob("*"):
   if p.is_file():actuals[str(p.relative_to(ROOT))]=p
  def argument(n):return Path(q["arguments"][q["arguments"].index("--"+n)+1])
  image=argument("image");assert content(read(image)[0])==IMAGE
  for p in(argument("client")/"heptatorch").glob("*.py"):inputs["inputs/client/heptatorch/"+p.name]=p
  inputs["inputs/"+role.upper()+"_CASES.json"]=argument("cases")
  if role=="overlap12":inputs["inputs/INSTALLED_SITE_MANIFEST.json"]=argument("manifest")
 for d in("controls","requests","preflight-process-v1","capture-process-v1"):
  for p in(ROOT/d).rglob("*"):
   if p.is_file()and "__pycache__"not in p.parts:inputs[str(p.relative_to(ROOT))]=p
 for p in ROOT.glob("*.json"):inputs[p.name]=p
 actuals.update(inputs)
 audit={"schema":"heptatorch.full3d4-native-application-stream-readback.v1","status":"PASS_ALL60_COMPLETE_STREAMS_AND_ACTUAL_BOUNDS",
  "cohorts":cohorts,"complete_case_count":60,"all_native_processes_reaped":True,"image":IMAGE,
  "new_native_Torch_or_VM_execution":False,"whole_SOURCE_qualification":False,"aggregate_cgroup_qualification":False}
 araw=enc(audit);(out/"COMPLETE_STREAM_AUDIT.json").write_bytes(araw)
 actuals["COMPLETE_STREAM_AUDIT.json"]=out/"COMPLETE_STREAM_AUDIT.json"
 rows=[]
 for name,p in sorted(actuals.items()):
  q=PurePosixPath(name);assert not q.is_absolute()and ".."not in q.parts and str(q)==name and "\\"not in name
  b,f=read(p);rows.append({"name":name,"original_path":str(p),"original_nine_fields":f,**pin(b)})
 manifest={"schema":"heptatorch.complete3d4-application-originals.v1","files":rows,"files_count":len(rows),
  "decoded_bytes":sum(x["bytes"]for x in rows),"image_stored_in_previous_complete_native_capsule":IMAGE,
  "reference_manifest_full_body_preserved":True,"reference_libraries_not_duplicated_in_this_capsule":True,
  "all_actual60_sessions_preserved":True,"no_model_or_native_reexecution_for_preservation":True}
 mraw=enc(manifest);(out/"MANIFEST.json").write_bytes(mraw);zp=out/"COMPLETE_APPLICATION_ORIGINALS.zip"
 with zipfile.ZipFile(zp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False)as z:
  zi=zipfile.ZipInfo("MANIFEST.json",(1980,1,1,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,mraw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  for row in rows:
   b,f=read(actuals[row["name"]]);assert pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")}and f==row["original_nine_fields"]
   zi=zipfile.ZipInfo(row["name"],(1980,1,1,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 with zipfile.ZipFile(zp)as z:
  assert z.namelist()==["MANIFEST.json"]+[r["name"]for r in rows]and z.read("MANIFEST.json")==mraw
  for row in rows:assert pin(z.read(row["name"]))=={k:row[k]for k in("bytes","sha256","git_blob_sha")}
  assert z.testzip()is None
 for row in rows:
  b,f=read(actuals[row["name"]]);assert pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")}and f==row["original_nine_fields"]
 zraw=zp.read_bytes();parts=[]
 for i,off in enumerate(range(0,len(zraw),196608)):
  raw=zraw[off:off+196608];name="part-%03d.json"%i
  carrier=enc({"schema":"heptatorch.exact.binary-part.v1","offset":off,"part_bytes":len(raw),"part_sha256":hashlib.sha256(raw).hexdigest(),"base64":base64.b64encode(raw).decode()})
  (out/name).write_bytes(carrier);assert(out/name).read_bytes()==carrier
  parts.append({"name":name,"offset":off,"raw":pin(raw),"carrier":pin(carrier)})
 report={"schema":"heptatorch.full3d4-application-capsule-transport.v1","status":"PASS","zip":pin(zraw),"parts":parts,
  "manifest":pin(mraw),"complete_stream_audit":pin(araw),"ZIP_members":len(rows)+1,"ZIP_decoded_bytes":manifest["decoded_bytes"]+len(mraw),
  "all_member_CRC_SHA_EOF":True,"all_original_inputs_unchanged":True,"native_executed":False,"Torch_executed":False,
  "source_VM_executed":False,"source_or_aggregate_cgroup_qualification":False,"elapsed_seconds":time.monotonic()-start}
 (out/"TRANSPORT.json").write_bytes(enc(report));print(json.dumps({k:report[k]for k in("status","zip","manifest","ZIP_members","ZIP_decoded_bytes","elapsed_seconds")}))
if __name__=="__main__":main()

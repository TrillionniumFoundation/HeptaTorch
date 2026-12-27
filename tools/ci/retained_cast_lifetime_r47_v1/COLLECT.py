import collections,hashlib,json,os,re,stat,struct,sys,zipfile
from pathlib import Path
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b
def actual_file(p):
 b=Path(p).read_bytes();e=dict(path=str(p),**pin(b));assert read(e)==b;return e,b
def put(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put(O/"CONTROLLER.py",Path(__file__).read_bytes());put(O/"REQUEST.raw.json",raw)
controls=json.loads(read(q["control_inverse"]));ci=controls["collector"];replayed=ci["whole_before"]
for before,after in ci["edits"]:assert replayed.count(before)==1;replayed=replayed.replace(before,after,1)
assert replayed==ci["whole_after"]==Path(__file__).read_text()
reverse=replayed
for before,after in reversed(ci["edits"]):assert reverse.count(after)==1;reverse=reverse.replace(after,before,1)
assert reverse==ci["whole_before"];collector_inverse=q["control_inverse"]
R=json.loads(read(q["report"]));H=json.loads(read(q["handoff"]));Q=json.loads(read(q["native_request"]))
assert H["report"]==q["report"]and R["status"]==H["status"]in(
 "PASS_ORIGINAL_DEFAULT1208_AND_INT642582_ON_ONE_CANDIDATE",
 "FAIL_ORIGINAL_DEFAULT1208_OR_INT642582_ON_ONE_CANDIDATE")
assert R["complete_original_populations"]and R.get("fatal_error")is None
assert R["public_cast1208"]["cases"]==1208 and R["int642582"]["cases"]==2582
A=json.loads(read(q["qualification_authority"]));assert A["schema"]=="github-actions.actual-bounded-stage.r47.v1"
assert A["timeout_seconds"]==3900 and A["memory_max_bytes"]==4294967296 and A["exit_code"]in(0,1)
assert not A["supervisor_timeout"]and A["output_complete"]and A["new_CI_execution"]and not A["original_ai395_readback"]
assert (A["exit_code"]==0)==R["status"].startswith("PASS_")
assert A["command"]==[sys.executable,"-I","-S","-B",q["native_controller"]["path"]]
assert A["stdin"]==q["native_request"]
budget=json.loads(read(A["observed_cgroup"]));assert budget["unit"]==A["unit"]and budget["memory_max"]=="4294967296"and budget["runtime_max_seconds"]==3900
assert budget["actual_command"]==A["command"]and budget["cwd"]==A["cwd"]
stdout=read(A["stdout"]);read(A["stderr"]);term=json.loads(stdout.splitlines()[-1])
assert term["handoff"]==q["handoff"]and term["report"]==q["report"]and term["fatal_error"]is None
assert read(q["native_controller"])==read(dict(path=str(Path(Q["output"])/"CONTROLLER.py"),**{k:q["native_controller"][k]for k in("bytes","sha256")}))
authority=put(O/"ACTUAL_CI_AUTHORITY.json",dict(qualification=A,budget=budget,original_ai395_readback=False))
artifacts=json.loads(read(R["all_qualifier_artifacts"]));assert len(artifacts)==R["artifact_count"]
total=0
for n,e in artifacts.items():
 assert e["path"]==str(Path(Q["output"])/n);total+=len(read(e))
assert total==R["artifact_bytes"]
assert {p.relative_to(Path(Q["output"])).as_posix()for name in("cast","rankn","contract","review","int64","boundaries")for role in("matching","canonical")for p in(Path(Q["output"])/(name+"-"+role)).rglob("*")if p.is_file()}==set(artifacts)
for e in json.loads(read(R["all_read_inputs"])).values():read(e)
expected={"cast":272,"rankn":280,"contract":4,"review":48,"int64":1260,"boundaries":31}
results={};failures={};complete_rows={}
for sr,qr in zip(R["stages"],R["qualifications"]):
 assert sr["name"]==qr["name"]+"-"+qr["role"]and sr["argv"]==qr["argv"]and sr["timeout_seconds"]==(120 if qr["name"]=="boundaries"else 300)and sr["address_space_limit_bytes"]==4294967296
 er,b=actual_file(Path(Q["output"])/"logs"/(sr["name"]+".json"));assert json.loads(b)==sr
 for stream in("stdout","stderr"):read(dict(path=str(Path(Q["output"])/sr[stream]),**sr[stream+"_identity"]))
 rr=json.loads(read(qr["result"]));rows=rr.get("rows",rr.get("observations"))
 assert len(rows)==rr["cases"]==expected[qr["name"]]==qr["cases"]and rr["passed"]==qr["passed"]==sum(x["passed"]for x in rows)
 assert rr["failed"]==qr["failed"]==len(rows)-qr["passed"]
 results[sr["name"]]=dict(result=qr["result"],cases=len(rows),passed=qr["passed"],failed=qr["failed"]);complete_rows[sr["name"]]=rows
 if qr["failed"]:
  failures[sr["name"]]=[dict(case_id=i,**v)for i,v in enumerate(rows)if not v["passed"]]
trace_facts=[];diagnosis={};selected={}
def split_frames(b,magic):
 out=[];p=0
 while p<len(b):
  assert p+16<=len(b)and b[p:p+8]==magic
  size=struct.unpack_from("<Q",b,p+8)[0];end=p+16+size
  assert end<=len(b);out.append(b[p:end]);p=end
 assert p==len(b);return out
for rel,e in artifacts.items():
 if not rel.endswith("/transport.json"):continue
 tr=json.loads(read(e));prefix=rel[:-len("transport.json")];reqs=read(artifacts[prefix+"requests.frames.bin"]);rsps=read(artifacts[prefix+"responses.frames.bin"])
 events=[json.loads(x)for x in read(artifacts[prefix+"frames.jsonl"]).splitlines()]
 rq=split_frames(reqs,b"HTOWNR01");rp=split_frames(rsps,b"HTOWNS01")
 assert len(events)==len(rq)==len(rp)==tr["attempted_frames"]==tr["completed_frames"]and tr["process_stopped"]and not tr["automatic_request_retry"]
 assert tr["binary_before"]=={k:Q["native"][k]for k in("bytes","sha256")}
 assert tr["stderr"]==pin(read(artifacts[prefix+"stderr.bin"]))and tr["stdout_after_responses"]==pin(read(artifacts[prefix+"stdout-after-responses.bin"]))
 assert tr["stderr"]["bytes"]==tr["stdout_after_responses"]["bytes"]==0
 if tr["clean_eof"]:assert tr["exit_code"]==0 and tr["binary_after"]==tr["binary_before"]
 frames=[];rejections=[];backward=[]
 for i,(request,response,event)in enumerate(zip(rq,rp,events),1):
  assert event["frame"]==i and event["request"]==pin(request)and event["response"]==pin(response)
  body=request[16:];magic,n,size,version=struct.unpack_from("<8s3Q",body)
  assert magic in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066")and size==len(body)and 32+64*n<=len(body)
  commands=[list(struct.unpack_from("<8Q",body,32+64*j))for j in range(n)]
  raw_response=response[16:];sm,sv,sc,status=struct.unpack_from("<8s3Q",raw_response);assert sm==b"HTORSP03"and sv==3 and event["status"]==status
  rows=[];p=32
  if status:assert sc==0 and len(raw_response)==32;rejections.append(dict(frame=i,status=status,commands=commands))
  else:
   assert sc==n
   for j in range(sc):
    op,err,value,count=struct.unpack_from("<4Q",raw_response,p);p+=32;assert err==0 and p+count<=len(raw_response)and op==commands[j][0]
    payload=raw_response[p:p+count];p+=count;rows.append(dict(opcode=op,value=value,payload_hex=payload.hex()))
   assert p==len(raw_response)
  fr=dict(frame=i,commands=commands,status=status,responses=rows,request=pin(request),response=pin(response))
  frames.append(fr)
  if any(c[0]in(57,58)for c in commands):backward.append(fr)
 trace_facts.append(dict(path=prefix,transport=e,frames=len(frames),clean_eof=tr["clean_eof"],exit_code=tr["exit_code"],native_rejections=rejections))
 parts=prefix.strip("/").split("/")
 if len(parts)==3 and parts[0]in failures:
  case_id=int(parts[2]);rr=next((v for v in failures[parts[0]]if v["case_id"]==case_id),None)
  if rr is not None:
   key=parts[0]+"/"+parts[2];diagnosis[key]=dict(case=rr,backward_frames=backward,native_rejections=rejections,last_commands=frames[-6:],exported_values=[f for f in frames if any(c[0]in(98,60006)for c in f["commands"])])
 if len(parts)==3 and parts[0]=="cast-matching"and int(parts[2])in(1,64,69,93,137,268):
  selected[parts[0]+"/"+parts[2]]=dict(case=complete_rows[parts[0]][int(parts[2])],transport=tr,frames=frames)
delta_pin=None;new_pass=None;regress=None
trace_pin=put(O/"COMPLETE_RECORDED_FRAME_CHECKS.json",trace_facts)
failure_pin=put(O/"COMPLETE_FAILURE_CLASSIFICATION.json",failures)
diagnosis_pin=put(O/"FAILURE_FRAME_LOCALIZATION.json",diagnosis)
selected_pin=put(O/"SELECTED_COMPLETE_CASE_FRAMES.json",selected)
I=json.loads(read(Q["source_index"]));rt=read(I["source82"]["tools/current_runtime/source/runtime.hepta"]).decode()
matches=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\n",rt));fn={}
for m in matches:
 end=rt.find("\nend\n",m.end());assert end>=0;fn[m.group(1)]=rt[m.start():end+5]
assert len(fn)==I["functions"]==4444
names=q["functions"];assert len(names)==len(set(names))and all(n in fn for n in names)
bodies={n:put(O/"source-functions"/(n+".hepta"),fn[n].encode())for n in names}
calls={n:sorted(set(re.findall(r'\{"function":"([^"]+)"\}',fn[n])))for n in names}
body_index=put(O/"SOURCE_FUNCTIONS.json",dict(source=I["source82"]["tools/current_runtime/source/runtime.hepta"],functions=bodies,calls=calls,all_names=sorted(fn)))
raw_index={n:dict(original_path=e["path"],**{k:e[k]for k in("bytes","sha256")})for n,e in artifacts.items()}
raw_index_bytes=(json.dumps(raw_index,sort_keys=True,indent=2)+"\n").encode()
archive_path=O/"COMPLETE_CURRENT_RAW_RECORDS.zip";unique={}
with zipfile.ZipFile(archive_path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as archive:
 archive.writestr("INDEX.json",raw_index_bytes)
 for name,e in artifacts.items():
  b=read(e);key=e["sha256"]
  if key in unique:assert unique[key]==pin(b)
  else:archive.writestr("blobs/"+key,b);unique[key]=pin(b)
with zipfile.ZipFile(archive_path,"r")as archive:
 assert set(archive.namelist())=={"INDEX.json"}|{"blobs/"+k for k in unique}and len(archive.namelist())==len(unique)+1
 assert archive.read("INDEX.json")==raw_index_bytes
 for key,e in unique.items():assert pin(archive.read("blobs/"+key))==e
raw_archive=actual_file(archive_path)[0]
fact=dict(status="PASS_NEW_CI_READBACK_OF_COMPLETE_ORIGINAL12_RECORDS",native_test_exit_code=A["exit_code"],authority=authority,original_report=q["report"],raw_archive=raw_archive,archive_unique_blobs=len(unique),archive_full_decode_verified=True,complete_artifacts=R["all_qualifier_artifacts"],artifact_count=len(artifacts),artifact_bytes=total,complete_input_count=len(json.loads(read(R["all_read_inputs"]))),results=results,trace_count=len(trace_facts),frame_count=sum(v["frames"]for v in trace_facts),clean_native_exits=sum(v["clean_eof"]for v in trace_facts),aborted_failed_case_exits=sum(not v["clean_eof"]for v in trace_facts),collector_inverse=collector_inverse,complete_case_delta=delta_pin,newly_passed_count=None,regression_count=None,parent_comparison="not performed: this is a new-host execution and the old complete raw corpus is not included",frame_checks=trace_pin,failures=failure_pin,diagnosis=diagnosis_pin,selected_complete_cases=selected_pin,source_functions=body_index,compiler_executed=False,native_executed=False,Torch_executed=False)
rp=put(O/"REPORT.json",fact);hp=put(O/"HANDOFF.json",dict(status=fact["status"],report=rp,actual_original_authorities=authority,source_functions=body_index,diagnosis=diagnosis_pin,selected_complete_cases=selected_pin,public_cast1208=R["public_cast1208"],int642582=R["int642582"],default_profile_promotion=False))
print(json.dumps(dict(status=fact["status"],handoff=hp,report=rp,frames=fact["frame_count"],traces=fact["trace_count"],selected_complete_cases=selected_pin),sort_keys=True),flush=True)

import hashlib,importlib.util,json,os,stat,struct,sys,traceback,zlib
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes()
 assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 inputs[str(p)]=dict(**pin(b),physical=ph);return b
def frames(raw,magic):
 result=[];at=0
 while at<len(raw):
  assert at+16<=len(raw);m,n=struct.unpack_from("<8sQ",raw,at);assert m==magic and 32<=n<=1<<20 and at+16+n<=len(raw)
  result.append(raw[at:at+16+n]);at+=16+n
 assert at==len(raw);return result
def decode(raw):
 m=owner.Memory(raw);tables={str(k):{str(t):list(r)for t,r in owner.live_rows(m,k).items()}for k in range(1,9)};nodes=[]
 assert 1<=m.q(8)<=65536
 for i in range(1,m.q(8)):
  words=owner.indexed_node(m,i);assert words[38]in(0,1)
  if words[38]:nodes.append(dict(node=i,words=list(words)))
 for token,row in tables["1"].items():
  words=owner.indexed_node(m,row[6]);assert words[24]==int(token)and words[38]==words[30]==1 and list(row[2:5])==list(words[27:30]);m.row(2,words[27]);m.row(3,words[28])
 return m,tables,nodes
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q))
outer=json.loads(read(q["native_report"]["path"],q["native_report"]));assert outer["status"]=="PASS_ACTUAL_TORCH_AND_NATIVE_LOW_RANK_SELF_MUL48"and outer["passed"]==outer["total"]==48 and not outer["fresh_native_replay"]
actual=json.loads(read(outer["native_report"]["path"],outer["native_report"]));assert actual["status"]=="PASS"and actual["passed"]==actual["total"]==48
assert str(Path(sys.executable).resolve())==actual["identity"]["executable"];read(Path(sys.executable).resolve(),actual["identity"]["executable_pin"])
cold=json.loads(read(q["cold_report"]["path"],q["cold_report"]));assert cold["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD";prod=cold["products"]["cold1"];image=prod["whole_products"]["heptatorch"];binary=Path(prod["directory"])/"heptatorch";read(binary,image);assert image==outer["image"]
client=Path(outer["client"]);members=sorted(p for p in client.rglob("*")if p.is_file());assert len(members)==14
for p in members:read(p)
assert pin(read(client/"heptatorch/_native.py"))==dict(bytes=18703,sha256="ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b")
sys.path.insert(0,str(client));from heptatorch._native import NativeSession,NativeError
path=Path(q["observer"]);source=read(path,dict(bytes=14175,sha256="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"));read(path.with_name("owner_client.py"),dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"))
spec=importlib.util.spec_from_file_location("exact_published_owner",path);owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
basis=Path(outer["native_report"]["path"]).parent;rows=[]
for case,comparison in zip(actual["cases"],outer["comparisons"]):
 name=case["id"];D=O/name;D.mkdir();r=dict(id=name,status="FAIL",snapshots=[]);at=0;replay=None
 try:
  assert name==comparison["id"]and case["status"]==comparison["status"]=="PASS"
  cb=read(basis/name/"report.json",comparison["actual_full_record_pin"]);assert json.loads(cb)==case
  transport=json.loads(read(basis/name/"wire/transport.json"));assert transport==case["transport"];assert transport["clean_eof"]and transport["exit_code"]==0 and transport["process_stopped"]and not transport["cleanup_errors"]
  req=read(basis/name/"wire/requests.frames.bin",transport["requests.frames.bin"]);rsp=read(basis/name/"wire/responses.frames.bin",transport["responses.frames.bin"])
  requests=frames(req,b"HTOWNR01");responses=frames(rsp,b"HTOWNS01");assert len(requests)==len(responses)==comparison["frames"]==transport["completed_frames"]
  snapshots=[]
  for label,row in case["physical"].items():
   cr=read(row["compressed"]["path"],row["compressed"]);z=zlib.decompressobj();raw=z.decompress(cr)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==row["raw"]
   m,tables,nodes=decode(raw);assert tables==row["all_eight_live_tables"]and nodes==row["complete_live_descriptors"]and m.live_counts()==row["live_counts"]and m.q(8)==row["next_node"]
   snapshots.append((row["frame"],label,row,raw))
  snapshots.sort(key=lambda t:(t[0],t[1]));assert len(snapshots)in(4,5)and snapshots[0][0]>=1
  root_row=case["physical"]["root_created"];root_token,root_tensor=next(iter(root_row["all_eight_live_tables"]["1"].items()));assert len(root_row["all_eight_live_tables"]["1"])==1
  root_words=next(x["words"]for x in root_row["complete_live_descriptors"]if x["node"]==root_tensor[6]);root=(root_tensor[6],root_words[27],root_words[28])
  with NativeSession(binary,expected_sha256=image["sha256"],trace_directory=D/"wire",timeout=30)as replay:
   assert replay.pid!=transport["pid"];reader=owner.proxy(replay)
   response_offset=0
   for number,(request,response)in enumerate(zip(requests,responses),1):
    magic,version,count,status=struct.unpack_from("<8s3Q",response,16);assert magic==b"HTORSP03"and version==3
    observed_status=0
    try:replay.exchange(request[16:])
    except NativeError as e:observed_status=e.status
    assert replay._completed==replay._attempted==number and observed_status==status
    with(D/"wire/responses.frames.bin").open("rb")as f:f.seek(response_offset);got=f.read(len(response)+1)
    assert got==response;response_offset+=len(response)
    while at<len(snapshots)and snapshots[at][0]==number:
     _,label,original,expected=snapshots[at];current=reader.owner();raw=current["bytes"];saved=put(D/"owners"/(label+".zlib"),zlib.compress(raw,9))
     assert current["length"]==original["length"]and current["live"]==original["live"]and raw==expected
     m,tables,nodes=decode(raw);assert tables==original["all_eight_live_tables"]and nodes==original["complete_live_descriptors"]and m.live_counts()==original["live_counts"]
     if label=="after_release":assert owner.descriptor_only_contract(raw,*root)and not nodes
     r["snapshots"].append(dict(label=label,frame=number,raw=pin(raw),compressed=saved,live_counts=m.live_counts(),complete_descriptors=len(nodes),full84_and_all8_tables_equal=True,all_bytes_equal=True,original_pointer=original["pointer"],replay_pointer=current["pointer"]))
     at+=1
   assert at==len(snapshots)
  tr=json.loads((D/"wire/transport.json").read_bytes());assert tr["clean_eof"]and tr["process_stopped"]and tr["exit_code"]==0 and not tr["cleanup_errors"]and tr["attempted_frames"]==tr["completed_frames"]==len(requests)and tr["binary_before"]==tr["binary_after"]==image
  assert(D/"wire/requests.frames.bin").read_bytes()==req and(D/"wire/responses.frames.bin").read_bytes()==rsp
  r.update(status="PASS",frames=len(requests),original_record=pin(cb),original_transport=pin((basis/name/"wire/transport.json").read_bytes()),transport=tr,whole_requests_equal=True,whole_responses_equal=True,only_descriptor_pages_remain=True)
 except BaseException:r.update(error=traceback.format_exc(),snapshots_consumed=at,replay_pid=None if replay is None else replay.pid)
 put(D/"REPORT.json",enc(r));rows.append(r)
assert len(rows)==len(actual["cases"])==len(outer["comparisons"])==48
assert members==sorted(p for p in client.rglob("*")if p.is_file())
for p,row in inputs.items():assert row["physical"]=={k:str(getattr(Path(p).lstat(),k))for k in F}and pin(Path(p).read_bytes())=={k:row[k]for k in("bytes","sha256")}
passed=sum(r["status"]=="PASS"for r in rows);total_frames=sum(r.get("frames",0)for r in rows);reads=sum(len(r["snapshots"])for r in rows);raw_bytes=sum(s["raw"]["bytes"]for r in rows for s in r["snapshots"])
okay=passed==48 and total_frames==outer["frames"]==q["expected_frames"]and reads==q["expected_snapshots"]
report=dict(schema="heptatorch.sgd-lowrank48-fresh-native-whole-owner-replay.r43.v1",status="PASS_FRESH_NATIVE48_ALL_FRAMES_AND_FULL_OWNER_BYTES"if okay else"FAIL_PRESERVED",passed=passed,total=48,frames=total_frames,full_owner_snapshots=reads,full_owner_bytes=raw_bytes,original_native_report=q["native_report"],cold_report=q["cold_report"],image=image,client=str(client),native_processes=48,fresh_native_replay=True,all_84_words_and_8_tables_compared=True,only_descriptor_pages_after_every_case=passed==48,all_inputs_bytes_and_nine_fields_unchanged=True,inputs=inputs,cases=rows,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,passed=passed,total=48,frames=total_frames,snapshots=reads,full_owner_bytes=raw_bytes,failed=[r["id"]for r in rows if r["status"]!="PASS"])),flush=True);sys.exit(0 if okay else 2)

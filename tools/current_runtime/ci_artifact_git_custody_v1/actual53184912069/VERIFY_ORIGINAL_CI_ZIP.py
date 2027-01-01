#!/usr/bin/env python3
"""Read the complete original CI archive, all members, and every canonical Git part."""
import base64,hashlib,json,os,resource,signal,time,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/root-ci53183514932-original-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.nice(max(0,19-os.nice(0)))
signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
raw=(ROOT/"HeptaTorch_CI53183514932_Original.zip").read_bytes();assert(len(raw),pin(raw)["sha256"])==(35467589,"7db7758c670e9b257dfe918fbff9515d2920df477727f00108ad69f2061aca6c")
ir=(ROOT/"COMPLETE_GIT_INDEX.json").read_bytes();assert(len(ir),pin(ir)["sha256"])==(246421,"bf2ec0c4437609d603ef673f562bbc78fe6026f7dc4a8ae5072ae0a570ea23cf")
index=json.loads(ir);assert pin(raw)==index["archive"]
report=dict(schema="heptatorch.root.actual53183514932.complete-ZIP-and-Git-parts.v1",status="FAIL",original_archive=pin(raw),original_index=pin(ir),original_JSON_reencoded=False,native_or_model_reexecuted=False,refs_changed=False)
with zipfile.ZipFile(ROOT/"HeptaTorch_CI53183514932_Original.zip")as z:
 infos=z.infolist();assert len(infos)==index["member_count"]==588
 total=0;selected=[]
 for info,w in zip(infos,index["members"]):
  name=info.filename;p=PurePosixPath(name);assert name==w["path"]and not p.is_absolute()and ".."not in p.parts and "\\"not in name
  assert info.file_size==w["bytes"]and info.compress_size==w["compressed_bytes"]and info.CRC==w["crc32"]and info.external_attr>>16==w["mode"]
  b=z.read(info);assert pin(b)=={k:w[k]for k in("bytes","sha256","git_blob_sha")}
  total+=len(b)
  if(name.endswith("/REPORT.json")or name.endswith("/TERMINAL.json"))and not name.startswith("preparation/installed/"):
   put(ROOT/"original-decoded"/name,b);selected.append(dict(path=name,**pin(b)))
 assert total==index["expanded_bytes"]==192518097
 fresh=z.read("native/result/cold/heptatorch");installed=z.read("preparation/installed/bin/heptatorch")
 assert fresh==installed and(len(fresh),pin(fresh)["sha256"])==(16445440,"663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057")
 fraw=z.read("final/REPORT.json");final=json.loads(fraw)
 assert final["status"]=="PASS_CURRENT_RELEASE_FOUR_ORIGINAL_STAGES_AND_FRESH_IMAGE"and final["whole_fresh_image_equal_installed"]is True
 assert final["head"]=="b2ea589a4706c225045754b4b826a3d31b3a2297"and final["runtime_qualified"]is False and final["full_SOURCE_admission"]is None and final["full_pytorch_rewrite_complete"]is False
 assert final["source_counts"]==dict(functions=4540,blocks=44506,instructions=210363,units_planned=64)
 assert final["original_source_job11116"]=="UNKNOWN"and len(final["all_original14_limits"])==14
part_rows=[]
for i,p in enumerate(index["parts"]):
 offset=i*393216;b=raw[offset:offset+393216]
 body=enc(dict(schema="heptatorch.fixed-ci-artifact.part.v1",archive=index["archive"],index=i,offset=offset,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),encoding="base64",data=base64.b64encode(b).decode()))
 q=pin(body);assert q=={k:p[k]for k in("bytes","sha256","git_blob_sha")}and p["offset"]==offset and p["decoded_bytes"]==len(b)
 put(ROOT/p["path"],body);part_rows.append(dict(path=p["path"],**q))
assert len(part_rows)==91
assert time.process_time()-cpu<=60 and time.monotonic()-start<=90
report.update(status="PASS_ALL588_ORIGINAL_MEMBERS_ALL91_GIT_PART_IDENTITIES_AND_FULL_FRESH_IMAGE_EQUALITY",member_count=588,expanded_bytes=total,part_count=91,parts=part_rows,selected_original_reports=selected,final_report=pin(fraw),fresh_image=pin(fresh),installed_image=pin(installed),original_stage_names=list(final["stages"]),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,all_original14_limits=final["all_original14_limits"],source_job11116="UNKNOWN",full_SOURCE_admission=None,runtime_qualified=False)
put(ROOT/"ROOT_COMPLETE_READBACK.json",enc(report));signal.alarm(0)
print(json.dumps({k:report[k]for k in("status","member_count","expanded_bytes","part_count","final_report","fresh_image","CPU_seconds","wall_seconds")}))

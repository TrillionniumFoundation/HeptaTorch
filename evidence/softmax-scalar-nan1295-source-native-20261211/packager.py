#!/usr/bin/env python3
"""Archive fixed scalar1295 source, one build and24 original native cases; no qualification rerun."""
import base64,hashlib,io,json,lzma,os,stat,struct,sys,tarfile,traceback,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
X=B/"softmax-scalar-nan1295-draft-v1";S=X/"source-v1";K=X/"cold-v1";N=X/"scalar-native-v1"
P=B/"publication-softmax-scalar-nan1295-source-native-v2"
PREVIOUS=B/"publication-softmax-scalar-nan1295-source-native-v1"
DP="tools/current_runtime/softmax_scalar_nan1295_v1";EP="evidence/softmax-scalar-nan1295-source-native-20261211"
SOURCE="1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0"
PARENT="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
IMAGE="3bf2e9145c7a6aad90fb80644bab15c7671020bb9b7f3ac0a708be49ce4efcd9"
ORIGINAL=C/"package-integrated-math-targeted1295-source-compiler-v2.py"
ORIGINAL_SHA="0b63162de37bcbef9be7f3845e48ccfc6105d49c3fb252e79e5160669d18ebe1"
ORIGIN=C/"package-softmax-scalar-nan1295-source-native-v2-derivation.json"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
raw=ORIGINAL.read_bytes();need(sha(raw)==ORIGINAL_SHA,"whole original archive utility")
u=type(sys)("original_readonly_archive_utility");u.__file__=str(ORIGINAL)
exec(compile(raw,str(ORIGINAL),"exec"),u.__dict__)
stable,write,dump,jsonfile,exact_tree,raw_call,authority,gitsha=(getattr(u,n)for n in
 ("stable","write","dump","jsonfile","exact_tree","raw_call","authority","gitsha"))
def frames(raw,magic):
 at=0;out=[]
 while at<len(raw):
  need(at+16<=len(raw)and raw[at:at+8]==magic,"whole framed stream")
  n=struct.unpack_from("<Q",raw,at+8)[0];at+=16
  need(at+n<=len(raw),"whole frame extent");out.append(raw[at:at+n]);at+=n
 need(at==len(raw),"complete EOF");return out

PINS={
 "source-v1/report.json": "a493428f704ff9da7620ff8e77f18a1199fbdcef1e95758cfcf820b25ecb5541",
 "source-v1/actual-authority-raw-v1.json": "c0fe861712791e2c75942bacb2e1be6f1770a0f99dcdedd23ff1526d802dc0ea",
 "cold-v1/build.json": "15103069c4379a89f8484f0e8acbd6d669ad801c487dcc3d7e129cc307a407d9",
 "cold-v1/actual-authority-raw-v1.json": "bc1f2f67de5eade970ebe2e346f5081d4ab56f8418796bb61e6a15144959f4f7",
 "scalar-native-v1/report.json": "f6c803ccf5b78f22e497975b9627e84a5b61afb98de0542b11be1717d0ed3c72",
 "scalar-native-v1/actual-authority-raw-v1.json": "4b79e1fcaed3d195a879cedb225de5847d06aeb022a24279563939c897f209ee",
 "scalar-native-v1/native-processes.json": "ba1fe3fa6a4200f9a4052e48f2a8fea387273e5504677255b427fc43429c94e2"
}

def validate():
 for name,pin in PINS.items():stable(X/name,pin)
 provenance=jsonfile(ORIGIN)
 current=stable(Path(__file__).resolve())[0]
 need(sha(current)==provenance["derived_sha256"],"whole current packager")
 recovered=current.decode()
 for e in reversed(provenance["edits"]):
  need(recovered.count(e["after"])==e["count"],"full packager inverse occurrence count")
  recovered=recovered.replace(e["after"],e["before"])
 need(recovered==provenance["original_full_source"] and recovered.encode()==stable(Path(provenance["original_path"]),provenance["original_sha256"])[0],"entire original failed packager restored")
 failed=jsonfile(PREVIOUS/"authoritative-terminal.json")
 failed_output=jsonfile(PREVIOUS/"authoritative-output.json")
 need(failed["job_id"]==failed_output["job_id"]=="1a266e27f3e-10ced-aa9f" and failed["state"]=="failed" and failed["exit_code"]==1
  and failed["output_complete"] and failed["output_durable"] and failed["terminal_publication_confirmed"]
  and not failed["timed_out"] and not failed["cancelled"],"preserved actual packaging-only failure")
 for role,n in(("stdout",0),("stderr",1582)):
  row=failed_output[role];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)==n and row["eof"]
   and row["text"].encode()==raw and failed["log_bytes"][role]==dict(seen=n,stored=n),"whole failed packager stream")
 need(jsonfile(PREVIOUS/"failure.json")["native_executed"]is False,"packaging failure is not native execution")
 sr=jsonfile(S/"report.json");br=jsonfile(K/"build.json");nr=jsonfile(N/"report.json");actual={}
 for key,root,job in(("source",S,"1a266ccf915-10ced-a985"),("cold",K,"1a266ceb6df-10ced-a9a5"),("native",N,"1a266d52491-10ced-a9ef")):
  a=jsonfile(root/"actual-authority-raw-v1.json");st=raw_call(a,"status_raw_call_tool_result");op=raw_call(a,"output_raw_call_tool_result")
  authority(st,op,job);actual[key]=dict(job=job,status=st,output=op,launch=a["original_launch_arguments"])
 need(json.loads(actual["source"]["output"]["stdout"]["text"])=={k:sr[k]for k in("status","source_sha256","functions","physical_units","changed_calls","native_executed")},"whole actual source summary")
 need(json.loads(actual["cold"]["output"]["stdout"]["text"])=={k:br[k]for k in("status","source_sha256","functions","units_planned","native_sha256","runtime_qualified")},"whole actual build summary")
 need([json.loads(x)for x in actual["native"]["output"]["stdout"]["text"].splitlines()]==[
  dict(stage="original-scalar-native",completed=16,total=24),dict(stage="original-scalar-native",completed=24,total=24),
  {k:nr[k]for k in("status","source_sha256","native_sha256","selected_original_cases","native_frames","native_processes")}],"all actual native stdout observations")
 need(sr["source_sha256"]==br["source_sha256"]==nr["source_sha256"]==SOURCE and sr["functions"]==br["functions"]==nr["functions"]==1295
  and sr["physical_units"]==br["units_planned"]==26 and br["native_sha256"]==nr["native_sha256"]==IMAGE,"one actual fixed candidate")
 need(sr["changed_calls"]==3 and sr["changed_complete_functions"]==["back_softmax"]and sr["unchanged_complete_functions"]==1294
  and sr["whole_parent_byte_inverse"]and sr["whole_three_composed_parent_inverses"]and sr["all_inputs_unchanged"],"exact source scope")
 need(br["status"]=="PASS_NATIVE_BUILD_ONLY"and br["objects_reused"]is False and br["runtime_qualified"]is False
  and br["all_inputs_unchanged"]and len(br["units"])==26 and len(br["processes"])==27,"one complete actual independent build")
 need(nr["status"]=="PASS_ALL_ORIGINAL_SCALAR_SOFTMIN_NATIVE_PREDICATES_ONLY"and nr["selected_original_cases"]==24
  and nr["selected_original_indexes"]==list(range(24))and nr["native_frames"]==946 and nr["native_processes"]==2
  and nr["owner_snapshots"]==461 and nr["inputs"]==217 and nr["all_original_predicates_unchanged"]and nr["all_inputs_unchanged"]
  and nr["counters"]==dict(audits=86,backwards=36,captures=188,frames=942,identity_returns=0,physical_reads=188,refusals=4,words=206),"complete native denominators")
 for key in("non_scalar_cases_executed","Torch_executed","interpreter_executed","reference_reexecuted","pure_readback_completed",
  "whole800_source_seal","two_cold_qualification","parent_runtime_qualification_transferred","full_pytorch_rewrite_complete"):
  need(nr[key]is False,"explicit scope boundary "+key)

 source=stable(S/"aggregate.hepta",SOURCE)[0];proof=jsonfile(S/"whole-source-derivation.json","533f7ba81747964d39646a51fe6676ed75f6fdb80212e87082b0cd0d555aff9b")
 before=stable(S/"before/back_softmax.hepta",proof["original_function_sha256"])[0];after=stable(S/"after/back_softmax.hepta",proof["derived_function_sha256"])[0]
 need(before==proof["original_function"].encode()and after==proof["derived_function"].encode(),"whole before and after")
 inverse=after
 for e in reversed(proof["edits"]):
  a,b=e["before"].encode(),e["after"].encode();need(e["count"]==1 and inverse.count(b)==1,"exact inverse count");inverse=inverse.replace(b,a,1)
 need(inverse==before and source.count(after)==1 and len(proof["edits"])==3,"whole three-call inverse")
 parent=source.replace(after,before,1)
 need(sha(parent)==PARENT and parent==stable(S/"restored-parent1295.hepta",PARENT)[0]
  ==stable(B/"integrated-math-targeted1295-draft-v1/source-v1/aggregate.hepta",PARENT)[0],"whole immediate parent inverse")
 need(before.split(b"block b4(",1)[1]==after.split(b"block b4(",1)[1],"all LogSoftmax and non-scalar dispatch unchanged")
 image=stable(K/"heptatorch",IMAGE)[0];need(len(image)==br["native_bytes"]and len(image)<=br["limits"]["link_bytes"]
  and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and struct.unpack_from("<H",image,18)[0]==62,"full bounded executable")
 need(stable(K/"runtime.hepta",SOURCE)[0]==source,"complete compiled aggregate")
 manifest=jsonfile(S/"partition/manifest.json",br["manifest_sha256"]);products=[];objects=[]
 need(len(manifest["units"])==26 and len({r["name"]for r in manifest["units"]})==26,"all26 source units")
 for entry,row,p in zip(manifest["units"],br["units"],br["processes"][:-1]):
  name=entry["name"];unit=stable(S/"partition"/entry["path"],entry["sha256"])[0]
  need(row["name"]==p["name"]==name and row["source_sha256"]==p["input_sha256"]==sha(unit)
   and stable(K/(name+".hepta"),sha(unit))[0]==unit and len(unit)==p["input_bytes"],"whole physical unit")
  obj=stable(K/(name+".o"),row["object_sha256"])[0];objects.append(obj)
  need(len(obj)==row["object_bytes"]==p["stdout_bytes"]and sha(obj)==p["stdout_sha256"]and len(obj)<=br["limits"]["object_bytes"]
   and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62,"whole bounded relocatable object")
  products.append(dict(name=name,source_path=str(K/(name+".hepta")),source_sha256=sha(unit),
   object_path=str(K/(name+".o")),object_bytes=len(obj),object_sha256=sha(obj),process=p))
 request=b"HIACGS01"+struct.pack("<3Q",26,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 need(stable(K/"link.request.bin")[0]==request,"entire linker request")
 need(br["processes"][-1]["name"]=="link"and br["processes"][-1]["input_sha256"]==sha(request)
  and br["processes"][-1]["stdout_sha256"]==IMAGE and br["processes"][-1]["stdout_bytes"]==len(image),"complete actual linker")
 for p in br["processes"]:need(p["exit_code"]==0 and p["started"]and p["stdout_EOF"]and p["stderr_EOF"]
  and p["stderr_bytes"]==0 and p["stderr_sha256"]==sha(b""),"all27 successful complete original streams")
 need({p.name for p in K.glob("*.o")}=={r["name"]+".o"for r in br["units"]},"complete26 object census")
 need(br["stack"]["maximum_path_bytes"]<=br["limits"]["stack_path_bytes"],"recorded actual stack bound")
 inputs=dict(source=jsonfile(S/"input-inventory.json"),cold=br["inputs"],native=jsonfile(N/"source-input-manifest.json"));supplied={}
 for rows in inputs.values():
  for spelling,meta in rows.items():
   p=Path(spelling);need(p.is_absolute(),"absolute actual input")
   if p.is_relative_to(X):need(any(p.is_relative_to(root)for root in(S,K,N)),"exclude every later main-native output")
   raw,mode=stable(p,meta["sha256"]);need(len(raw)==meta["bytes"],"whole original input extent")
   if "mode"in meta:need(mode==meta["mode"],"original input mode")
   row=dict(bytes=len(raw),sha256=sha(raw),mode=mode);need(spelling not in supplied or supplied[spelling]==row,"single input identity");supplied[spelling]=row
 need(len(inputs["native"])==217 and len(inputs["cold"])==32,"complete original input sets")
 selected=jsonfile(N/"selected-original-references.json")
 paths=[Path(p)for p,row in inputs["native"].items()if row["sha256"]==nr["original_main_reference_sha256"]]
 need(len(paths)==1,"one complete fixed reference")
 allrows=json.loads(stable(paths[0],nr["original_main_reference_sha256"])[0])
 need(isinstance(allrows,list),"fixed reference is one complete JSON array")
 need(len(allrows)==1576 and [row for row in allrows if row["specification"]["shape"]==[]]==selected
  and [row["specification"]["index"]for row in selected]==list(range(24)),"entire original24 rows selected from all1576")
 for row in selected:need(jsonfile(N/"expected"/("case-%04d.json"%row["specification"]["index"]))==row,"entire original per-case expected object")
 need(len(stable(N/"case-results.jsonl")[0].decode().splitlines())==24,"all24 actual result records")
 return sr,br,nr,actual,inputs,supplied,products

def custody():
 owners=jsonfile(N/"owner-manifest.json");need(len(owners)==461,"all original unique Owner states")
 sizes={};owner_rows=[]
 for digest,row in owners.items():
  need(digest==row["sha256"]and Path(row["path"]).parts==("owners",digest+".owner.xz"),"exact original Owner path")
  packed=stable(N/row["path"],row["compressed_sha256"])[0];need(len(packed)==row["compressed_bytes"],"complete compressed Owner")
  decoder=lzma.LZMADecompressor();decoded=decoder.decompress(packed,max_length=(64<<20)+1)
  need(decoder.eof and not decoder.unused_data and len(decoded)==row["bytes"]<=64<<20 and sha(decoded)==digest,"complete original Owner decompression")
  sizes[digest]=len(decoded);owner_rows.append(dict(sha256=digest,bytes=len(decoded),path=str(N/row["path"]),compressed_sha256=sha(packed),compressed_bytes=len(packed)))
 need({p.name for p in (N/"owners").iterdir()}=={r["path"].split("/")[-1]for r in owners.values()},"exact whole Owner directory")
 processes=jsonfile(N/"native-processes.json");need(len(processes)==2,"two actual native children")
 count=errors=0;checked=[];seen=set()
 for process in processes:
  d=Path(process["directory"]);need(d.parent==N and d.name in("native-000","native-001"),"only original child directories")
  t=jsonfile(d/"transport.json");end=jsonfile(d/"native-terminal.json")
  need(process["transport"]==t and process["terminal"]==end and t["pid"]==end["pid"]==process["pid"]
   and t["frames"]==end["frames"]==process["frames"]and t["exit_code"]==end["exit_code"]==0
   and end["stdout_EOF_observed_by_frozen_finish"]and end["stderr_EOF_observed_by_frozen_finish"]
   and t["executable_sha256"]==end["executable_sha256"]==IMAGE and t["responses_before_stdin_eof"],"whole native terminal and transport")
  reqraw=stable(d/"requests.frames.bin")[0];resraw=stable(d/"responses.frames.bin")[0]
  requests=frames(reqraw,b"HTOWNR01");responses=frames(resraw,b"HTOWNS01")
  eventraw=stable(d/"owner-events.jsonl",end["owner_events_sha256"])[0]
  need(len(eventraw)==end["owner_events_bytes"],"complete Owner event stream");events=[json.loads(x)for x in eventraw.decode().splitlines()]
  need(len(requests)==len(responses)==len(events)==len(t["rows"])==process["frames"],"whole actual frame census")
  previous=None
  for i,(req,res,event,row)in enumerate(zip(requests,responses,events,t["rows"]),1):
   need(event["frame"]==row["frame"]==i and event["pid"]==row["pid"]==process["pid"]and row["stdin_open"]
    and event["request_sha256"]==sha(req)and event["request_bytes"]==len(req)
    and event["response_sha256"]==sha(res)and event["response_bytes"]==row["response_bytes"]==len(res),"every complete actual request and response")
   for side in("before","after"):
    owner=event[side];digest=owner["sha256"]
    need(digest in owners and all(owner[k]==v for k,v in owners[digest].items())
     and owner["length"]==owner["bytes"]==sizes[digest]and owner["live"]==1
     and ((owner["pointer"]==0)==(owner["length"]==0)),"every complete physical Owner reference")
    seen.add(digest)
   if previous is not None:need(event["before"]==previous,"complete Owner continuity across original frames")
   previous=event["after"];need(len(res)>=32,"complete response header")
   if struct.unpack_from("<Q",res,24)[0]:errors+=1
  count+=len(events);checked.append(dict(directory=str(d),pid=process["pid"],frames=len(events),
   request_sha256=sha(reqraw),response_sha256=sha(resraw),owner_events_sha256=sha(eventraw)))
 need(count==946 and errors==4 and seen==set(owners),"all946 frames/four errors/every full Owner")
 return dict(frames=checked,total_native_frames=count,original_refusals=errors,owner_snapshots=owner_rows,
  owner_uncompressed_bytes=sum(sizes.values()),all_original_full_owner_bytes_verified=True,numerical_gate_reexecuted=False)

def main():
 P.mkdir(parents=True,exist_ok=False)
 try:
  sr,br,nr,actual,inputs,supplied,products=validate();physical=custody()
  roots=[("source",S),("cold",K),("scalar-native",N)];trees={k:exact_tree(v)for k,v in roots}
  extra={C/"derive-softmax-scalar-nan1295-v1.py":"77e34d2daf55619c18b70514ec83a4a713ad727ac8ce8dbb9eb52607f986ccf8",
   C/"run-softmax-scalar-nan1295-original-scalar-native-v1.py":"e5e087b69a0b05ee558297a94bc8506cae374b424826cb4c54cecadc8bac9d6b",
   B/"publication-integrated-math-targeted1295-source-compiler-v2/manifest.json":"4af116cfac53653864f359c2fcf9beece17ba021de957e8e6372bb278bc5795b",
   ORIGINAL:ORIGINAL_SHA,ORIGIN:sha(stable(ORIGIN)[0]),Path(__file__).resolve():sha(stable(Path(__file__).resolve())[0]),
   C/"package-softmax-scalar-nan1295-source-native-v1.py":"c91defed6cd424948da657af4bea6563cf82312d06f53acc57d17f2a5a950efb",
   C/"package-softmax-scalar-nan1295-source-native-v1-origin.json":"d6fe3671c4ad913e12e04d3b79a9cad1fa14eb10aca336ffdf103694518d6848",
   PREVIOUS/"failure.json":"8c2598f4c617b61abe2247f3246188752d08973025e28c96567bb9c1427310e1",
   PREVIOUS/"authoritative-terminal.json":"8c20483ffa8019555ff253a4d3bd5abd2336f03817f6b2bf7a731bf08ae7c18a",
   PREVIOUS/"authoritative-output.json":"1c8053abeeb82e41d5fdabb4180efd109760be16c7e6f7c47e372283bda294c7"}
  selected={p for rows in trees.values()for p in rows}|{Path(p)for p in supplied}|set(extra)
  logical=sum(p.stat().st_size for p in selected);available=os.statvfs(B).f_bavail*os.statvfs(B).f_frsize
  required=16*1024**3+8*logical+64*1024**2
  need(available>=required,"preserve original16GiB cold reserve plus measured archive/restoration headroom")
  cas=P/"objects";cas.mkdir();objects={};originals={};byphysical={}
  def add(path,name,pin=None):
   path=Path(path);data,mode=stable(path,pin);need(not name.startswith("/")and".."not in Path(name).parts,"safe archive name")
   if str(path)in byphysical:return byphysical[str(path)]
   need(name not in originals,"unique original");digest=sha(data)
   if digest not in objects:write(cas/digest,data,0o400);objects[digest]=dict(sha256=digest,bytes=len(data))
   else:need((cas/digest).read_bytes()==data,"entire duplicate CAS object")
   row=dict(path=name,physical_path=str(path),bytes=len(data),sha256=digest,mode=mode)
   originals[name]=row;byphysical[str(path)]=row;return row
  for label,root in roots:
   for p in trees[label]:add(p,label+"/"+p.relative_to(root).as_posix(),PINS.get(p.relative_to(X).as_posix()))
  for p,row in sorted(supplied.items()):add(Path(p),"inputs/"+Path(p).relative_to("/").as_posix(),row["sha256"])
  for p,pin in sorted(extra.items()):add(p,"inputs/"+p.relative_to("/").as_posix(),pin)
  files=sorted(originals.values(),key=lambda r:r["path"])
  census=[dict(label=k,path=str(root),files=[p.relative_to(root).as_posix()for p in trees[k]])for k,root in roots]
  scope=dict(source_sha256=SOURCE,parent_source_sha256=PARENT,native_sha256=IMAGE,functions=1295,
   changed_functions=["back_softmax"],changed_calls=3,unchanged_functions=1294,physical_compiler_units=26,compiler_and_link_processes=27,
   independent_cold_builds=1,original_scalar_cases=24,original_main_cases=1576,successful_backward_calls=36,original_refusals=4,
   gate_frames=942,initialization_frames=4,total_native_frames=946,native_processes=2,unique_full_owner_snapshots=461,
   all26_objects_and_native_elf_included=True,all946_frames_and_full_owner_originals_included=True,
   all24_complete_fixed_reference_rows_included=True,all_immediate_source_cold_native_inputs_included=True,
   recursive_historical_proof_closure_claimed=False,later_main_native_directories_enumerated=False,
   full1576_executed=False,pure_numerical_replay=False,whole800_source_seal=False,two_cold_qualification=False,
   new_Torch_reference_executed=False,previous_qualification_transferred=False)
  catalog=dict(schema="heptatorch.scalar-softmax1295.complete-source-native-cas.v1",
   files=files,objects=[objects[k]for k in sorted(objects)],closed_roots=census,scope=scope)
  ep=P/"payload"/EP;dp=P/"payload"/DP;ep.mkdir(parents=True);dp.mkdir(parents=True)
  catalog_raw=(json.dumps(catalog,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();write(ep/"complete-members.json",catalog_raw)
  print(json.dumps(dict(stage="complete-source-cold-scalar-census",originals=len(files),original_bytes=sum(r["bytes"]for r in files),
   cas_objects=len(objects),cas_bytes=sum(r["bytes"]for r in objects.values()),free_bytes=available,required_bytes=required)),flush=True)
  archive=P/"complete.cas.tar.xz"
  with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=6)as z:
   with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT)as tf:
    def member(name,data):
     info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o400;info.mtime=info.uid=info.gid=0;info.uname=info.gname=""
     tf.addfile(info,io.BytesIO(data))
    member("catalog.json",catalog_raw)
    for digest in sorted(objects):member("objects/"+digest,(cas/digest).read_bytes())
  archive_raw=archive.read_bytes();parts=[]
  for ordinal,off in enumerate(range(0,len(archive_raw),9000000)):
   part=archive_raw[off:off+9000000];name="archive/complete.cas.tar.xz.part-%04d"%ordinal;write(ep/name,part)
   parts.append(dict(path=name,bytes=len(part),sha256=sha(part),git_blob_sha1=gitsha(part)))
  index=dict(schema="heptatorch.scalar1295.source-native-archive-index.v1",archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),
   catalog_sha256=sha(catalog_raw),parts=parts,complete_original_files=len(files),complete_original_bytes=sum(r["bytes"]for r in files),
   binary_blobs_uploaded=False,scope=scope)
  dump(ep/"archive-index.json",index);write(ep/"restore.py",u.RESTORE_SOURCE.encode())
  restore_module=type(sys)("scalar1295_actual_restore");exec(compile(u.RESTORE_SOURCE,str(ep/"restore.py"),"exec"),restore_module.__dict__)
  restored=restore_module.restore(ep/"archive-index.json",P/"roundtrip")
  for row in files:
   live,mode=stable(Path(row["physical_path"]),row["sha256"]);p=P/"roundtrip/restored"/row["path"]
   need(p.read_bytes()==live and len(live)==row["bytes"]and mode==row["mode"]==stat.S_IMODE(p.stat().st_mode),"complete physical restoration equals live original")
  for label,root in roots:need([p.relative_to(root).as_posix()for p in exact_tree(root)]==next(x["files"]for x in census if x["label"]==label),"closed original directory census unchanged")

  production=[]
  for name in("aggregate.hepta","build.py","partition.py","owners.hepta","step_impl.hepta",
   "whole-source-derivation.json","input-inventory.json","before/back_softmax.hepta","after/back_softmax.hepta"):
   data,mode=stable(S/name);write(dp/name,data,mode);production.append(dict(path=DP+"/"+name,original=str(S/name),sha256=sha(data)))
  for name in("derive-softmax-scalar-nan1295-v1.py","run-softmax-scalar-nan1295-original-scalar-native-v1.py"):
   data,mode=stable(C/name,extra[C/name]);write(dp/"validation"/name,data,mode)
   production.append(dict(path=DP+"/validation/"+name,original=str(C/name),sha256=sha(data)))
  for label,root,names in(("source",S,("report.json","actual-authority-raw-v1.json","partition/manifest.json")),
   ("cold",K,("build.json","actual-authority-raw-v1.json")),
   ("scalar-native",N,("report.json","actual-authority-raw-v1.json","source-build-admission.json",
    "selected-original-references.json","original-reference-custody-reports.json","case-results.jsonl",
    "source-input-manifest.json","owner-manifest.json","native-processes.json"))):
   for name in names:write(ep/"actual"/label/name,stable(root/name)[0])
  dump(ep/"frozen-inputs.json",dict(source=inputs["source"],cold=inputs["cold"],scalar_native=inputs["native"],
   all_complete_immediate_input_bytes_archived=True))
  dump(ep/"all26-objects-and-native.json",dict(objects=products,executable=dict(path=str(K/"heptatorch"),
   bytes=br["native_bytes"],sha256=IMAGE),all_complete_bytes_in_archive=True))
  dump(ep/"complete-native-custody.json",physical)
  dump(ep/"parent-package-dependency.json",dict(parent_source_sha256=PARENT,
   parent_production_directory="tools/current_runtime/integrated_math_targeted1295_v1",
   parent_publication_manifest_path=str(B/"publication-integrated-math-targeted1295-source-compiler-v2/manifest.json"),
   parent_publication_manifest_sha256=extra[B/"publication-integrated-math-targeted1295-source-compiler-v2/manifest.json"],
   parent_full_aggregate_in_this_archive=True,all_immediate_bound_inputs_in_this_archive=True,
   historical_transitive_proof_packages_not_recursively_rearchived=True,parent_qualification_not_transferred=True))
  dump(ep/"production-map.json",production);write(ep/"packager.py",stable(Path(__file__))[0]);write(ep/"packager-origin.json",stable(ORIGIN)[0])
  for name in("failure.json","authoritative-terminal.json","authoritative-output.json"):
   write(ep/"packaging-v1"/name,stable(PREVIOUS/name,extra[PREVIOUS/name])[0])
  dump(ep/"validation.json",dict(status="PASS_COMPLETE_SCALAR_SOURCE_BUILD_NATIVE_ARCHIVE_RESTORATION_ONLY",scope=scope,
   actual_jobs={k:v["job"]for k,v in actual.items()},all_three_actual_authorities_complete=True,
   all3_calls_and_whole_parent_inverses=True,all26_objects_and_link_input=True,all946_frames_and461_Owner_bytes=True,
   all_directory_censuses_and_live_original_bytes_unchanged=True,restoration=restored,
   packager_compiler_executed=False,packager_linker_executed=False,packager_native_executed=False,packager_Torch_executed=False))
  notes=("# Scalar Softmax NaN backward correction: source and original24 native cases\n\n"
   "Aggregate1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0 changes exactly three calls in the scalar Softmax branch of back_softmax: two multiplications and one subtraction use existing private exact helpers. Complete before/after bodies, the three-call inverse and whole-source inverse recover parentaae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78. All1294 other functions, scalar LogSoftmax, rank-positive dispatch, global arithmetic and independent owners/build support are unchanged. Source job1a266ccf915-10ced-a985 passed the original parser, full SSA/signature and26-unit partition gates.\n\n"
   "Independent build1a266ceb6df-10ced-a9a5 freshly compiled all26 units and linked image3bf2e9145c7a6aad90fb80644bab15c7671020bb9b7f3ac0a708be49ce4efcd9. All26 complete objects, unit sources, executable, linker request, stack report and27 actual process receipts are recoverable. This is one independent build, not two-cold or whole800 qualification.\n\n"
   "Native job1a266d52491-10ced-a9ef passed every original rank-zero Softmin case in the fixed1576-case reference:24 cases,36 successful backward calls and4 original refusals. Original gate.py and native_session.py were unchanged. Two native children produced946 total frames:942 gate frames plus4 initialization frames. The archive contains all request/response streams,461 unique complete Owner originals in their original XZ representation, all frame events,24 complete fixed reference rows and complete immediate input identity maps. Packaging decompressed and fully hashed every Owner and checked all946 frames against the actual event records. The original case3 positive-NaN leaf expectation now matches. No new Torch reference or HIA model was run.\n\n"
   "Scope remains24 original scalar cases. The other1552 main cases,40 Saved-alias cases,110 lifecycle cases and separate36-axis gate are not qualified by this packet. Numerical pure replay, whole800 and two-cold qualification are not claimed. Later main-native directories were not enumerated. The immediate parent source/compiler packet is an explicit dependency. This archive includes every actual immediate input consumed by the source/build/scalar runs; it does not recursively close all older proof histories or transfer an ancestor result.\n\n"
   "Run restore.py --index archive-index.json --output NEW_DIRECTORY to recover every declared original with exact bytes and physical modes. Raw H authority and full streams are retained. Git executable modes are normalized independently. Actual binary upload is proved only by later Git API receipts. Packaging performs no compiler, linker, native, Torch or model execution; only root changes Git trees, commits or refs.\n")
  notes+="\nPackaging v1 failed before archiving because it treated the frozen reference JSON array as JSONL. Its complete script, actual failed H status and both streams are preserved. Packaging v2 reads the whole document as specified by the unchanged frozen_reference.py; a complete script inverse restores v1. No source, native case, reference, assertion or budget was changed.\n"
  write(dp/"README.md",notes.encode());write(ep/"README.md",notes.encode());write(ep/"RESULTS.md",notes.encode())
  payload=[];entries=[]
  for p in sorted((P/"payload").rglob("*"),key=lambda p:p.relative_to(P/"payload").as_posix()):
   if not p.is_file():continue
   data,mode=stable(p);name=p.relative_to(P/"payload").as_posix();gitmode="100755"if mode&0o111 else"100644"
   row=dict(path=name,bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),mode=gitmode,
    physical_mode=mode,physical_path=str(p));payload.append(row);e=dict(path=name,mode=gitmode,type="blob")
   if "/archive/"in name:e["sha"]=row["git_blob_sha1"]
   else:e["content"]=data.decode("utf-8")
   entries.append(e)
  dump(P/"manifest.json",dict(schema="heptatorch.complete-publication-files.v1",files=payload,scope=scope,
   root_owns_commit_and_ref=True,binary_blobs_uploaded=False));dump(P/"tree-entries.json",entries)
  need((P/"tree-entries.json").stat().st_size<16*1024**2,"complete inline tree below16MiB")
  summary=dict(status="PASS_PREPARED_SCALAR1295_SOURCE_SINGLE_BUILD_AND24_NATIVE_ARCHIVE_ONLY",
   source_sha256=SOURCE,native_sha256=IMAGE,functions=1295,scalar_cases=24,native_frames=946,
   payload_files=len(payload),payload_bytes=sum(r["bytes"]for r in payload),production_files=len(production)+1,
   original_files=len(files),original_bytes=sum(r["bytes"]for r in files),cas_objects=len(objects),
   cas_bytes=sum(r["bytes"]for r in objects.values()),archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),
   parts=parts,manifest_sha256=sha(stable(P/"manifest.json")[0]),tree_entries_sha256=sha(stable(P/"tree-entries.json")[0]),
   actual_physical_roundtrip=True,later_main_native_excluded=True,full1576_qualification=False,
   pure_numerical_replay=False,two_cold_qualification=False,whole800_source_seal=False,binary_blobs_uploaded=False,git_mutated=False)
  dump(P/"report.json",summary)

  transport=P/"zlib-transport-v1";transport.mkdir();rows=[]
  for label,name in(("scalar1295-tree","tree-entries.json"),("scalar1295-manifest","manifest.json"),("scalar1295-report","report.json")):
   data=stable(P/name)[0];packed=zlib.compress(data,9);folder=transport/label;folder.mkdir();write(folder/"complete-original.zlib",packed);chunks=[]
   for i,off in enumerate(range(0,len(packed),45000)):
    piece=packed[off:off+45000];encoded=base64.b64encode(piece);filename="chunk-%04d.txt"%i;write(folder/filename,encoded)
    chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
   row=dict(label=label,original_path=str(P/name),original_bytes=len(data),original_sha256=sha(data),
    compressed_bytes=len(packed),compressed_sha256=sha(packed),chunks=chunks);dump(folder/"index.json",row);rows.append(row)
  dump(transport/"report.json",dict(status="PASS_COMPLETE_TEXT_TRANSPORT_PREPARATION_ONLY",files=rows))
  binary=P/"binary-transport-v1";binary.mkdir()
  for ordinal,part in enumerate(parts):
   data=stable(ep/part["path"],part["sha256"])[0];folder=binary/("part-%04d"%ordinal);folder.mkdir();chunks=[]
   for i,off in enumerate(range(0,len(data),45000)):
    piece=data[off:off+45000];encoded=base64.b64encode(piece);filename="chunk-%04d.txt"%i;write(folder/filename,encoded)
    chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
   dump(folder/"index.json",dict(original_path=str(ep/part["path"]),bytes=len(data),sha256=sha(data),
    git_blob_sha1=gitsha(data),chunks=chunks,encoding="base64",chunk_raw_bytes=45000))
  print(json.dumps(summary,sort_keys=True),flush=True)
 except BaseException:
  if not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_READ_ONLY_SCALAR1295_ARCHIVE",
   traceback=traceback.format_exc(),compiler_executed=False,native_executed=False))
  raise
if __name__=="__main__":main()

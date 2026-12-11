#!/usr/bin/env python3
"""Archive the completed exact1247 fixed36 axis native/pure run without rerunning qualification."""
import base64,hashlib,io,json,lzma,os,stat,struct,sys,tarfile,traceback,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";R=B/"HeptaTorch"
O=B/"softmax-axis36-exact1247-native-and-pure-v1";N=O/"native";Q=O/"readback"
A=R/"tools/current_runtime/softmax_axis36_qualification_exact1247_v1";S=B/"softmax-axis36-native-draft-v1/source-v1"
P=B/"publication-axis36-exact1247-native-and-pure-v1"
DP="tools/current_runtime/softmax_axis36_qualification_exact1247_v1";EP="evidence/softmax-axis36-exact1247-native-and-pure-20261211"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6";IMAGE="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b"
CONTRACT="a66c3991791982de11d291d5afb031a5bd28e761456a7edff7c92cd9beca7e6e"
UTILITY=C/"package-softmax-exact1247-two-cold-increment-v1.py";UTILITY_SHA="25a25e7b1604b7af8e458c31c6cec0171cc9867585d4a9ef4fb2825832aaa761"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
u=type(sys)("fixed_archive_utility");u.__file__=str(UTILITY)
utility=UTILITY.read_bytes();need(sha(utility)==UTILITY_SHA,"whole previously exercised archive utility")
exec(compile(utility,str(UTILITY),"exec"),u.__dict__)
stable,write,dump,authority,gitsha=(getattr(u,n)for n in("stable","write","dump","authority","gitsha"))
def js(path,pin=None):return json.loads(stable(path,pin)[0])
def tree(root):
 rows=[]
 for p in sorted(root.rglob("*")):
  s=p.lstat();need(not p.is_symlink(),"no symlink in original tree")
  if stat.S_ISREG(s.st_mode):rows.append(p)
  else:need(stat.S_ISDIR(s.st_mode),"ordinary files and directories only")
 return rows
def call(r):
 need(not r.get("isError"),"actual H response succeeded")
 return r.get("structuredContent")or json.loads(next(x["text"]for x in r["content"]if x["type"]=="text"))
def frames(raw,magic):
 at=0;rows=[]
 while at<len(raw):
  need(at+16<=len(raw)and raw[at:at+8]==magic,"complete frame prefix")
  n=struct.unpack_from("<Q",raw,at+8)[0];at+=16;need(at+n<=len(raw),"whole frame body");rows.append(raw[at:at+n]);at+=n
 need(at==len(raw),"entire frame stream EOF");return rows
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","resource.prlimit","resource.setrlimit"):raise RuntimeError("read-only packaging refuses subprocesses and resource changes")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")
 if event=="open"and args and isinstance(args[0],(str,bytes)):
  p=args[0].decode()if isinstance(args[0],bytes)else args[0]
  if p=="/proc"or p.startswith("/proc/"):raise RuntimeError("no fresh process observations")
PINS={Path(k):v for k,v in {
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/report.json": "937c44390a1adc90c313cd9cb7f96b8b08bb3eeb1b2e3f643edb2d99d905a303",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/readback/report.json": "f0d5be2c46e04fa09c4e83ba10cd4f9981dbaf594daf7b63b6320832cf539e64",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/authoritative-terminal-v1.json": "f67a03e917c1e5959bbcc422749eeb2968d186efa28f1357f5ef8267080c0de4",
  "/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/softmax_axis36_qualification_exact1247_v1/source-contract.json": "a66c3991791982de11d291d5afb031a5bd28e761456a7edff7c92cd9beca7e6e",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/native/native-processes.json": "f664d7ccc204dc72223c1f86ddae85680f690680557466e522ad7fcc26d3d407",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/native/native-000/native-terminal.json": "7f29de614bcd3a588925732973b1eedca1679247b474881099fa76370f2a7494",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-native-draft-v1/source-v1/report.json": "574cfd5eba09411c9cfb30b3a2ec8cdbdd15fdd45e25a510d1bcd0eedbe1bf4b",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/native/source-input-manifest.json": "1494de9ec645d6fb83834df9b72d867adae8b1c096550d77325daa9d46100c7f",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/readback/read-files.json": "7d22a24d3c6479493b35b5144127a598df3027957ee498e8bbf4e9920e9dd924",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/native/owner-manifest.json": "c87a066a55af50f2ef9567c9a91e270b37a335d8c6f1bf272fb25cf2f16426f7",
  "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-softmax-axis36-exact1247-native-and-pure-v1.py": "836b73d253d797b491ca775218daff7d6c25f622cd84af31ed667a9c16b435a9",
  "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-softmax-axis36-exact1247-native-and-pure-v1-derivation.json": "5ca8cf89ed3ced474b4e456a7bfe6be30528a7d644d0b2a4443a06d38acc6859",
  "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/install-softmax-axis36-native-qualifier-v1.py": "690b980f62a19a7dfe81f53dd12b0df74aa1fbbfb7c7dca885996873a8b868b1",
  "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/check-softmax-axis36-native-controller-v1.py": "e4d0ac261314ba06b94b6f5398be68c454c4bc6560491991f9ab601140f8768b",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/native/report.json": "af19ae52e82ffb5d26cf3b12640006b4044c0bd49c82917b50d65c65201b1589",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-exact1247-native-and-pure-v1/authoritative-output-v1.json": "264cd2477a72994f358f98139431a220f1eef13460096b65e72ce942ed616eec",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-native-draft-v1/source-v1/authoritative-terminal.json": "e4bf493f917bc5280e6261d81e5ffbc1b985c611a7dcdfd7d089ee20fcd54233",
  "/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-native-draft-v1/source-v1/authoritative-output.json": "046007aaa68ccba9c337fa8a6eebf4c2b769e40aff2a1a3ae39471480f99563e",
  "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/axis36-root-independent-complete-authority-v1.json": "61618e7c35435e72a43e28bb420fbffb5e2534ec3c7ce49b9ded6f8ee4d21444",
  "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-softmax-exact1247-two-cold-increment-v1.py": "25a25e7b1604b7af8e458c31c6cec0171cc9867585d4a9ef4fb2825832aaa761"
}.items()}
def validate():
 for path,pin in PINS.items():stable(path,pin)
 final=js(O/"report.json");pure=js(Q/"report.json");native=js(N/"report.json");contract=js(A/"source-contract.json")
 terminal=js(O/"authoritative-terminal-v1.json");output=js(O/"authoritative-output-v1.json")
 authority(terminal,output,"1a266ac8e2a-10ced-a7f6")
 independent=js(C/"axis36-root-independent-complete-authority-v1.json")
 rst=call(independent["status_raw_call_tool_result"]);rop=call(independent["output_raw_call_tool_result"]);authority(rst,rop,"1a266ac8e2a-10ced-a7f6")
 need(rop==output and all(rst[k]==terminal[k]for k in terminal if k!="at_unix_ms"),"root independently observed complete actual authority")
 need(output["stdout"]["size"]==7876 and output["stdout"]["text"].rstrip().endswith(stable(O/"report.json")[0].decode().rstrip()),"actual emitted exact final report")
 need(final["status"]=="PASS_FIXED36_AXIS_NATIVE_AND_COMPLETE_PURE"and native["status"]=="PASS_COMPLETE_FIXED36_AXIS_NATIVE_PREDICATES"and pure["status"]=="PASS_COMPLETE_FIXED36_AXIS_NUMERICAL_AND_PHYSICAL_REPLAY","all original actual successes")
 for report in(final,native,pure):
  need(report["source_sha256"]==SOURCE and report["native_sha256"]==IMAGE and report["functions"]==1247
   and report["cases"]==report["graph_checks"]==36 and report["softmax_cases"]==report["softmin_cases"]==18
   and report["differentiable_forwards"]==report["no_autograd_cases"]==18 and report["qualification_of_other_candidates_transferred"]is False
   and report["full_pytorch_rewrite_complete"]is False,"one exact fixed36 forward scope")
 need(final["backward_matrix_executed"]is final["allocation_resource_qualification"]is final["original1576_40_110_reexecuted"]is False,"original qualification exclusions")
 need(final["native_report_sha256"]==PINS[N/"report.json"]and final["readback_report_sha256"]==PINS[Q/"report.json"]
  and native["source_contract_sha256"]==pure["source_contract_sha256"]==CONTRACT,"entire source/report linkage")
 for key in("complete_execution_directory_verified","all_original_requests_responses_and_owner_bytes_consumed","raw_F32_words_exact","physical_metadata_exact","whole_input_physical_storage_unchanged","complete_public_graph_topology_exact","process_execution_and_proc_access_refused_by_audit_hook"):
  need(pure[key]is True,"original full pure scope "+key)
 need(pure["native_executed_by_reader"]is pure["Torch_executed_by_reader"]is False,"no original pure execution")
 need(native["numerical_checks"]==pure["complete_numerical_checks"]==dict(audits=72,backwards=0,captures=108,frames=594,identity_returns=0,physical_reads=108,refusals=0,words=456),"all original numerical counters")
 need(native["frames"]==pure["frames"]==603 and native["native_processes"]==pure["native_processes"]==3
  and pure["physical_owner_files"]==308 and pure["physical_owner_bytes"]==214600368,"all original physical denominators")
 for key in("reference_custody","original36_reference_custody"):
  c=pure[key];need(len(c["original_checks"])==11 and all(c["original_checks"].values())and c["original_eleven_checks_recomputed_from_raw_inputs"]
   and c["actual_process_verified"]and c["full_installation_provenance_verified"],"all11 actual custody checks")
 for key in("installed_wheel_custody","original36_installed_wheel_custody"):
  c=pure[key];need(c["installed_wheel_members_verified"]==12567 and c["installed_wheel_bytes_verified"]==751277549
   and c["torch_shared_libraries_verified"]==12 and c["complete_installed_raw_snapshot_verified"]and c["complete_official_wheel_archive_verified"]
   and c["actual_mapped_torch_cpu_code_verified"],"complete wheel/code custody")
 need(len(final["processes"])==2,"native then pure")
 for row,name,budget in zip(final["processes"],("all-native-gates","complete-physical-and-numeric-replay"),(10800,7200)):
  d=O/name;need(row==js(d/"process.json")and row["name"]==name and row["timeout_seconds"]==budget
   and row["exit_code"]==0 and not row["timed_out"]and row["stdout_EOF"]and row["stderr_EOF"],"full actual child receipt")
  intent=js(d/"intent.json");need(intent["argv"]==row["argv"]and intent["timeout_seconds"]==budget,"original child intent and budget")
  for channel,meta in row["streams"].items():need(len(stable(d/channel,meta["sha256"])[0])==meta["bytes"],"full original child stream")
 sr=js(S/"report.json");authority(js(S/"authoritative-terminal.json"),js(S/"authoritative-output.json"),"1a266a0cfdf-10ced-a75e")
 need(sr["source_contract_sha256"]==CONTRACT and sr["actual_source_refusals"]==29 and sr["local_files"]==16 and sr["reference_files"]==58
  and sr["source_only"]and not sr["native_executed"],"actual source-only preparation")
 need(len(contract["local_inputs"])==16 and len(contract["reference_inputs"])==58 and contract["candidate_source_sha256"]==SOURCE,"whole original contract")
 for name,pin in contract["local_inputs"].items():stable(A/name,pin)
 for name,row in contract["reference_inputs"].items():
  raw,mode=stable(Path(name),row["sha256"]);need(len(raw)==row["bytes"]and mode==row["mode"],"all original fixed reference bytes")
 original=js(B/"softmax-normalization-axis-reference-v1/observations.json","cd82dae641277b6d6ce195a89c229e33d75f54a5f47270c2bd9ea542be0934d0")
 need(len(original)==36 and len(stable(N/"actual-cases.jsonl")[0].splitlines())==36,"all36 original and actual rows")
 for i,row in enumerate(original):need(js(N/"expected"/("case-%04d.json"%i))==row,"entire per-case expectation")
 src=js(N/"source-input-manifest.json");need(len(src)==1946 and src==native["source_inputs"],"whole1946 source capture")
 for name,row in src.items():
  raw,mode=stable(Path(name),row["sha256"]);need(raw==stable(N/row["snapshot"],row["sha256"])[0]and len(raw)==row["bytes"]and mode==row["mode"],"all original source/build bytes and snapshots")
 return final,native,pure,contract,src
def physical():
 owners=js(N/"owner-manifest.json");need(len(owners)==308,"all308 Owner originals");total=0
 for digest,row in owners.items():
  need(digest==row["sha256"]and row["path"]=="owners/"+digest+".owner.xz","exact original Owner identity")
  packed=stable(N/row["path"],row["compressed_sha256"])[0];need(len(packed)==row["compressed_bytes"],"whole compressed Owner")
  decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed,max_length=(64<<20)+1)
  need(decoder.eof and not decoder.unused_data and len(raw)==row["bytes"]<=64<<20 and sha(raw)==digest,"whole decoded Owner");total+=len(raw)
 need(total==214600368 and {p.name for p in(N/"owners").iterdir()}=={Path(r["path"]).name for r in owners.values()},"complete Owner directory and raw bytes")
 processes=js(N/"native-processes.json");need(len(processes)==len({r["pid"]for r in processes})==3,"three actual children");n=0;seen=set()
 for i,p in enumerate(processes):
  d=N/p["path"];need(p["path"]=="native-%03d"%i and p["family"]=="softmax-axis"and p["first_case"]==i*16 and p["cases"]==min(16,36-i*16),"complete original session order")
  t=js(d/"transport.json",p["transport_sha256"]);end=js(d/"native-terminal.json",p["terminal_sha256"])
  need(t["pid"]==end["pid"]==p["pid"]and t["frames"]==end["frames"]==p["frames"]and t["exit_code"]==end["exit_code"]==p["exit_code"]==0
   and t["executable_sha256"]==end["executable_sha256"]==IMAGE and p["stdout_EOF"]and p["stderr_EOF"]
   and end["stdout_EOF_observed_by_frozen_finish"]and end["stderr_EOF_observed_by_frozen_finish"],"whole original native terminal")
  requests=frames(stable(d/"requests.frames.bin",p["requests_sha256"])[0],b"HTOWNR01");responses=frames(stable(d/"responses.frames.bin",p["responses_sha256"])[0],b"HTOWNS01")
  eventraw=stable(d/"owner-events.jsonl",p["owner_events_sha256"])[0];need(len(eventraw)==end["owner_events_bytes"],"full event stream")
  events=[json.loads(x)for x in eventraw.splitlines()];need(len(requests)==len(responses)==len(events)==len(t["rows"])==p["frames"],"all original frames")
  previous=None
  for frame,(req,res,e,row)in enumerate(zip(requests,responses,events,t["rows"]),1):
   need(e["frame"]==row["frame"]==frame and e["pid"]==row["pid"]==p["pid"]and e["request_sha256"]==sha(req)and e["request_bytes"]==len(req)
    and e["response_sha256"]==sha(res)and e["response_bytes"]==row["response_bytes"]==len(res),"complete actual request response and Owner event")
   for side in("before","after"):
    v=e[side];digest=v["sha256"];need(digest in owners and all(v[k]==val for k,val in owners[digest].items())and v["length"]==v["bytes"]and v["live"]==1,"complete physical Owner reference");seen.add(digest)
   if previous is not None:need(e["before"]==previous,"whole Owner continuity")
   previous=e["after"]
  n+=p["frames"]
 need(n==603 and seen==set(owners),"all603 frames and every308 Owner")
 return dict(frames=n,owner_files=308,owner_bytes=total,processes=processes,all_raw_frames_and_owner_bytes_verified=True,numerical_predicates_reexecuted=False)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure packaging interpreter")
 sys.addaudithook(audit);P.mkdir(parents=True,exist_ok=False)
 try:
  final,native,pure,contract,src=validate();physical_result=physical()
  roots=[("execution",O),("source-preparation",S),("qualifier",A)];trees={k:tree(v)for k,v in roots}
  need(os.statvfs(B).f_bavail*os.statvfs(B).f_frsize>24*1024**3,"preserve16GiB reserve and archive/restore headroom")
  cas=P/"objects";cas.mkdir();objects={};originals={};byphysical={}
  def add(path,name,pin=None):
   path=Path(path);raw,mode=stable(path,pin);need(not Path(name).is_absolute()and".."not in Path(name).parts,"safe original path")
   if str(path)in byphysical:
    row=byphysical[str(path)];need(row["sha256"]==sha(raw)and row["bytes"]==len(raw)and row["mode"]==mode,"unchanged repeated original");return row
   need(name not in originals,"unique original name");digest=sha(raw)
   if digest not in objects:write(cas/digest,raw,0o400);objects[digest]=dict(sha256=digest,bytes=len(raw))
   else:need((cas/digest).read_bytes()==raw,"entire duplicate CAS bytes")
   row=dict(path=name,physical_path=str(path),bytes=len(raw),sha256=digest,mode=mode);originals[name]=row;byphysical[str(path)]=row;return row
  for k,root in roots:
   for path in trees[k]:add(path,k+"/"+path.relative_to(root).as_posix(),PINS.get(path))
  for collection in(src,contract["reference_inputs"]):
   for name,row in collection.items():add(Path(name),"inputs/"+Path(name).relative_to("/").as_posix(),row["sha256"])
  for path,pin in PINS.items():add(path,"inputs/"+path.relative_to("/").as_posix(),pin)
  add(Path(__file__),"packager/"+Path(__file__).name)
  all_read=js(Q/"read-files.json");need(len(all_read)==16444,"entire actual pure input map");omitted={}
  wheel=R/"build/pytorch-reference-wheel.whl";installed=R/"build/pytorch-reference-installed"
  for name,row in sorted(all_read.items()):
   path=Path(name);raw,mode=stable(path,row["sha256"]);need(len(raw)==row["bytes"]and mode==row["mode"],"all16444 original pure input bytes unchanged")
   if path==wheel or path.is_relative_to(installed):omitted[name]=dict(row,reason="shared official wheel/install bytes remain external; full original custody and snapshots included")
   else:add(path,"inputs/"+path.relative_to("/").as_posix(),row["sha256"])
  need(len(omitted)==12568 and all(name not in byphysical for name in omitted),"only12567 installed members and one official wheel external")
  print(json.dumps(dict(stage="complete-originals-and16444-inputs",originals=len(originals),cas_objects=len(objects),external_wheel_files=len(omitted)),sort_keys=True),flush=True)
  ep=P/"payload"/EP;ep.mkdir(parents=True);dp=P/"payload"/DP;files=sorted(originals.values(),key=lambda r:r["path"])
  scope=dict(cases=36,softmax=18,softmin=18,graph_checks=36,native_processes=3,native_frames=603,physical_owner_files=308,physical_owner_bytes=214600368,
   backwards=False,resource_qualification=False,original1576_40_110=False,other_candidate_qualification_transferred=False,full_pytorch_rewrite_complete=False,
   default800_unchanged=True,complete_execution_and_pure_outputs_included=True,complete_immediate_native_inputs_included=True,
   all16444_actual_pure_inputs_verified=True,external_official_wheel_entities=12568,full_offline_wheel_reconstruction=False,packager_native_executed=False,packager_Torch_executed=False)
  catalog=dict(schema="heptatorch.axis36.complete-native-pure-cas.v1",files=files,objects=[objects[k]for k in sorted(objects)],
   roots=[dict(label=k,path=str(root),files=[p.relative_to(root).as_posix()for p in trees[k]])for k,root in roots],external_official_wheel_inputs=omitted,scope=scope)
  catalograw=(json.dumps(catalog,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();write(ep/"complete-members.json",catalograw)
  archive=P/"complete.cas.tar.xz"
  with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=6)as z:
   with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT)as tf:
    def member(name,raw):
     ti=tarfile.TarInfo(name);ti.size=len(raw);ti.mode=0o400;ti.mtime=ti.uid=ti.gid=0;ti.uname=ti.gname="";tf.addfile(ti,io.BytesIO(raw))
    member("catalog.json",catalograw)
    for digest in sorted(objects):member("objects/"+digest,(cas/digest).read_bytes())
  raw=stable(archive)[0];parts=[]
  for i,off in enumerate(range(0,len(raw),9000000)):
   piece=raw[off:off+9000000];name="archive/complete.cas.tar.xz.part-%04d"%i;write(ep/name,piece)
   parts.append(dict(path=name,bytes=len(piece),sha256=sha(piece),git_blob_sha1=gitsha(piece)))
  index=dict(schema="heptatorch.axis36.native-pure-archive-index.v1",archive_bytes=len(raw),archive_sha256=sha(raw),catalog_sha256=sha(catalograw),parts=parts,complete_original_files=len(files),complete_original_bytes=sum(r["bytes"]for r in files),scope=scope)
  dump(ep/"archive-index.json",index);write(ep/"restore.py",u.RESTORE_SOURCE.encode())
  rest=type(sys)("axis36_restore");exec(compile(u.RESTORE_SOURCE,str(ep/"restore.py"),"exec"),rest.__dict__);restored=rest.restore(ep/"archive-index.json",P/"roundtrip")
  for row in files:
   original,mode=stable(Path(row["physical_path"]),row["sha256"]);target=P/"roundtrip/restored"/row["path"]
   need(target.read_bytes()==original and mode==row["mode"]==stat.S_IMODE(target.stat().st_mode),"all restored original bytes and modes")
  for k,root in roots:need(tree(root)==trees[k],"closed original directory census unchanged")
  production=[]
  for path in trees["qualifier"]:
   data,mode=stable(path);name=path.relative_to(A).as_posix();write(dp/name,data,mode);production.append(dict(path=DP+"/"+name,original=str(path),sha256=sha(data)))
  for name in("run-softmax-axis36-exact1247-native-and-pure-v1.py","run-softmax-axis36-exact1247-native-and-pure-v1-derivation.json","install-softmax-axis36-native-qualifier-v1.py","check-softmax-axis36-native-controller-v1.py"):
   data,mode=stable(C/name,PINS[C/name]);write(dp/"validation"/name,data,mode);production.append(dict(path=DP+"/validation/"+name,original=str(C/name),sha256=sha(data)))
  for root,label,names in((O,"coordinator",("report.json","authoritative-terminal-v1.json","authoritative-output-v1.json")),(N,"native",("report.json","native-processes.json","owner-manifest.json")),(Q,"pure",("report.json",)),(S,"source",("report.json","authoritative-terminal.json","authoritative-output.json","controls/report.json"))):
   for name in names:write(ep/"actual"/label/name,stable(root/name)[0])
  write(ep/"root-actual-authority.json",stable(C/"axis36-root-independent-complete-authority-v1.json")[0])
  dump(ep/"production-map.json",production);dump(ep/"physical-custody.json",physical_result)
  dump(ep/"validation.json",dict(status="PASS_ACTUAL_AXIS36_SOURCE_NATIVE_PURE_AND_COMPLETE_ARCHIVE_RESTORATION",source_sha256=SOURCE,native_sha256=IMAGE,scope=scope,
   original_source_job="1a266a0cfdf-10ced-a75e",original_native_pure_job="1a266ac8e2a-10ced-a7f6",all16444_read_files_rehashed=True,all_actual_child_budgets_unchanged=True,restoration=restored))
  write(ep/"packager.py",stable(Path(__file__))[0]);write(ep/"archive-utility.py",utility)
  note=("# Fixed36 Softmax/Softmin axis native execution and complete pure readback\n\n"
   "Original job1a266ac8e2a-10ced-a7f6 completed both required children with exit0, complete stdout/stderr EOF and unchanged10800/7200-second budgets. The source241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6 and imagef5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b identify the original1247 candidate and cold pair, distinct from later candidates.\n\n"
   "All36 original axis forwards passed:18Softmax/18Softmin,18differentiable/18no-grad,36graph checks,456 exactF32 words and108 captures. Three native children emitted603 complete frames and308 unique physical Owner states totaling214600368 decoded bytes. The original pure reader consumed every request, response and Owner, verified all11 original custody predicates and12567 installed members, and executed neither HIA nor Torch. Original numeric predicates were reused; independent reimplementation is not claimed.\n\n"
   "Included are the complete native/pure execution directories, all1946 immediate native inputs, all58 fixed reference originals, actual source controls,17 qualifier files and complete original controllers. All16444 pure input files were rehashed. Exactly12567 shared installed-wheel members plus the official wheel archive remain external physical dependencies with full identities in the catalog. Original custody, before/after snapshots and code mappings are included; full offline wheel reconstruction is not claimed. Two-cold evidence was published at5ee9704c96ae5668915da1f0ea34c44e5b6d3cff.\n\n"
   "Every included original was physically restored and compared in full with modes. Packaging checked all603 frame/event chains and decoded every308 Owner. It executed no compiler, linker, model, HIA, Torch, numerical gate or process observer. Actual Git upload/publication receipts follow separately.\n\n"
   "Scope is fixed36 forward/graph axis behavior only. Original1576 backward,40 Saved-alias,110 lifecycle, resource tests, arbitrary dtype/device/layout domains, later sources and full PyTorch contracts are not qualified here. Canonical800 and full-contract counts remain unchanged. Restore with restore.py --index archive-index.json --output NEW_DIRECTORY.\n")
  write(ep/"README.md",note.encode());write(ep/"RESULTS.md",note.encode());entries=[];payload=[]
  for path in tree(P/"payload"):
   data,mode=stable(path);name=path.relative_to(P/"payload").as_posix();gitmode="100755"if mode&0o111 else"100644"
   row=dict(path=name,bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),mode=gitmode,physical_mode=mode,physical_path=str(path));payload.append(row);e=dict(path=name,mode=gitmode,type="blob")
   if "/archive/"in name:e["sha"]=row["git_blob_sha1"]
   else:e["content"]=data.decode("utf-8")
   entries.append(e)
  dump(P/"manifest.json",dict(schema="heptatorch.complete-publication-files.v1",files=payload,scope=scope,root_owns_commit_and_ref=True,binary_blobs_uploaded=False));dump(P/"tree-entries.json",entries)
  need((P/"tree-entries.json").stat().st_size<16*1024**2,"bounded inline tree")
  report=dict(status="PASS_PREPARED_ACTUAL_AXIS36_NATIVE_PURE_AND_COMPLETE_ARCHIVE",source_sha256=SOURCE,native_sha256=IMAGE,functions=1247,payload_files=len(payload),production_files=len(production),
   original_files=len(files),original_bytes=sum(r["bytes"]for r in files),cas_objects=len(objects),archive_bytes=len(raw),archive_sha256=sha(raw),parts=parts,
   manifest_sha256=sha(stable(P/"manifest.json")[0]),tree_entries_sha256=sha(stable(P/"tree-entries.json")[0]),actual_physical_roundtrip=True,scope=scope,git_mutated=False)
  dump(P/"report.json",report);transport=P/"zlib-transport-v1";transport.mkdir();rows=[]
  for label,name in(("axis36-tree","tree-entries.json"),("axis36-manifest","manifest.json"),("axis36-report","report.json")):
   data=stable(P/name)[0];packed=zlib.compress(data,9);folder=transport/label;folder.mkdir();write(folder/"complete-original.zlib",packed);chunks=[]
   for i,off in enumerate(range(0,len(packed),45000)):
    part=packed[off:off+45000];encoded=base64.b64encode(part);filename="chunk-%04d.txt"%i;write(folder/filename,encoded)
    chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(part),raw_sha256=sha(part)))
   item=dict(label=label,original_path=str(P/name),original_bytes=len(data),original_sha256=sha(data),compressed_bytes=len(packed),compressed_sha256=sha(packed),chunks=chunks)
   dump(folder/"index.json",item);rows.append(item)
  dump(transport/"report.json",dict(status="PASS_COMPLETE_TEXT_TRANSPORT_PREPARATION_ONLY",files=rows));binary=P/"binary-transport-v1";binary.mkdir()
  for ordinal,part in enumerate(parts):
   data=stable(ep/part["path"],part["sha256"])[0];folder=binary/("part-%04d"%ordinal);folder.mkdir();chunks=[]
   for i,off in enumerate(range(0,len(data),45000)):
    piece=data[off:off+45000];encoded=base64.b64encode(piece);filename="chunk-%04d.txt"%i;write(folder/filename,encoded)
    chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
   dump(folder/"index.json",dict(original_path=str(ep/part["path"]),bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),chunks=chunks,encoding="base64",chunk_raw_bytes=45000))
  print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  if not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_READONLY_AXIS36_PACKAGING",traceback=traceback.format_exc(),native_executed=False))
  raise
if __name__=="__main__":main()

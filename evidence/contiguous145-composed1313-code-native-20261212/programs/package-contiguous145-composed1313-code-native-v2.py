#!/usr/bin/env python3
"""Read-only selection of frozen145 source/reference/results, portable CAS and full restore verification."""
from pathlib import Path,PurePosixPath
import base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
D=B/"tensor-contiguous-memory-format-draft-v1";S=D/"source-v1"
PUB=B/"publication-contiguous145-composed1313-code-native-v2";PAY=PUB/"payload"
E="evidence/contiguous145-composed1313-code-native-20261212"
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
FILES={};SELECTED={};EXTERNAL={};CAS={};WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"whole stable original "+str(p))
 digest=sha(raw);need(h is None or digest==h,"whole pinned original "+str(p))
 row=dict(bytes=len(raw),sha256=digest,mode=stat.S_IMODE(a.st_mode))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"all repeated originals unchanged");WATCH[str(p)]=row;return raw
def put(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 os.chmod(p,mode)
def payload(rel,raw,role,origin=None,mode=0o644):
 need(rel not in FILES and not PurePosixPath(rel).is_absolute()and ".."not in PurePosixPath(rel).parts,"unique safe Git payload")
 p=PAY/rel;put(p,raw,mode)
 FILES[rel]=dict(path=rel,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100755"if mode&0o111 else"100644",original_mode=mode,physical_path=str(p),origin=origin,role=role)
def select(p,role,direct=None):
 p=Path(p);raw=read(p);meta=WATCH[str(p)];rid="originals/"+str(p).lstrip("/")
 if str(p)not in SELECTED:
  SELECTED[str(p)]=dict(original_path=str(p),restored_path=rid,bytes=len(raw),sha256=sha(raw),mode=meta["mode"],role=role)
  if sha(raw)not in CAS:
   cp=PUB/"cas"/sha(raw);put(cp,raw,0o444);CAS[sha(raw)]=dict(path=str(cp),bytes=len(raw))
 if direct is not None and direct not in FILES:payload(direct,raw,role,str(p),meta["mode"])
 return raw
def external(p,reason,known=None):
 p=Path(p)
 if known is None:
  raw=read(p);row=WATCH[str(p)]
 else:row=known
 EXTERNAL[str(p)]=dict(path=str(p),bytes=row["bytes"],sha256=row["sha256"],mode=row.get("mode"),reason=reason,included_in_selected_archive=False)
def small_tree(root,gitroot,role="production"):
 need(root.is_dir(),"required source directory "+str(root))
 for p in sorted(root.rglob("*")):
  if p.is_file():
   need(p.suffix in(".py",".json",".hepta",".md",".txt"),"explicit source extension "+str(p));select(p,role,gitroot+"/"+p.relative_to(root).as_posix())
def authority(p,job,success=True,warning=False):
 bindings={"1a2678cbee1-10ced-b1a4":["status","output","50f3ba41edd8e7a33a7289d924c79371dfa046742804091dbebe341bf0833f10"],"1a2678040da-10ced-b122":["status_tool_result_raw","complete_output_tool_result_raw","3045c635ad103f2427d41d0565b59dffe2b010295ab29db2983ffd353ba48e92"],"1a2679ddad6-10ced-b2b4":["terminal","output","9560b4ace8a7f4202587bc108ae94586003d4baf1744052cc7e7490f8ff0e04a"],"1a26796ce0b-10ced-b239":["terminal","output","ea2233c59a21047ba4445fde820d8ef99fb8af5668c971e891e5463c474a0b58"],"1a267b75736-10ced-b3fa":["status","output","a86820de931775f857fd953e9eaa30d614567ef883a742b57b101f91b43b578c"],"1a267bca853-10ced-b446":["status","output","5dcbf67df62a389f1f2ece13fe6093efca4ce521952e71ca01200411b4124649"],"1a267bf4301-10ced-b46f":["status","output","6a4e2467c78cf474e22822cdd6145db91a911cec5faa5fded9f26af49e6ae049"],"1a267bd46cd-10ced-b451":["status","output","1b84c8d38a52f247f7dbdd1c9b43fe11c5e2192a888bdc0e6730537f495fb9b1"]}
 sk,ok,pin=bindings[job];a=json.loads(read(p,pin))
 def tool(v):
  need(isinstance(v,dict)and v.get("isError")is False,"original successful tool response");rows=[r for r in v["content"]if r["type"]=="text"];need(len(rows)==1,"one exact original tool text");return json.loads(rows[0]["text"])
 st=tool(a[sk]);out=tool(a[ok])
 need(st["job_id"]==out["job_id"]==job and st["state"]==("succeeded"if success else"failed")and st["exit_code"]==(0 if success else 1)and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual original terminal")
 for stream in("stdout","stderr"):
  r=out[stream];raw=bytes.fromhex(r["bytes_hex"]);need(r["offset"]==0 and r["eof"]is True and r["size"]==r["next_offset"]==len(raw)and raw==r["text"].encode(),"full original output bytes")
  need(st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"]==len(raw)and st["log_synced"][stream]is True and st["log_truncated"][stream]is False and st["log_errors"][stream]is None,"full durable streams")
 if success and not warning:need(out["stderr"]["size"]==0,"expected empty error stream")
 return st,out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated pack only")
 derivation=json.loads(read(C/"package-contiguous145-composed1313-code-native-v2-derivation.json"))
 recovered=read(Path(__file__),derivation["derived_sha256"]).decode()
 for edit in reversed(derivation["edits"]):
  need(recovered.count(edit["after"])==edit["count"],"whole packager inverse exact occurrence")
  recovered=recovered.replace(edit["after"],edit["before"],edit["count"])
 need(recovered.encode()==read(Path(derivation["original_path"]),derivation["original_sha256"]),"entire original packager preserved")
 PUB.mkdir(parents=True,exist_ok=False);PAY.mkdir();(PUB/"cas").mkdir()
 select(B/"publication-contiguous145-composed1313-code-native-v1/actual-authority-raw-v1.json","original-package-schema-failure",E+"/history/package-v1-actual-authority.json")
 critical={
 D/"source-v1/aggregate.hepta":"3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625",
 D/"source-v1/source-contract.json":"8eda3007ba8f944faf0e792799b5b8c445cd993010e9ed17c2d9e02ce02ebfa2",
 D/"reference-v1/observations.jsonl":"b6d5175f55e7e4fe6defa08e468d41a062a811aec647900e0b578526a39e2604",
 D/"reference15-v2/observations.jsonl":"6c402be1338b63ebf9e1e90b6996e3a3f01093da9dde0dafb5a6aa624a4cd99e",
 D/"native-composed1313-v3/report.json":"2992e68d0c07aea3908a76138688ce8c76fa14384d549b55b6fc0bdae0998b7e",
 D/"pure-composed1313-v3/report.json":"ef5337e3af44bc5cd5b1767da41c8ec7563f01c8d870ddadb7e9155ca5746a4d",
 D/"model-composed1313-v3/report.json":"70d67f9fd6f24240ffe75e1ef3e2346d4f68316b0975e2bcdc80917872acd381",
 T/"tensor_memory_format_contiguous_qualification_v3/execution-contract.json":"9953aee01aba15be7be8813a4be45cbd1c3e6544a42f21a402142c64102cfc18"}
 for p,h in critical.items():read(p,h)
 original_rows=[json.loads(line)for line in read(D/"reference-v1/observations.jsonl").splitlines()]
 supplemented_rows=[json.loads(line)for line in read(D/"reference15-v2/observations.jsonl").splitlines()]
 def original13(value):
  if isinstance(value,dict):return {k:original13(v)for k,v in value.items()if k not in("is_view","base_is_none")}
  if isinstance(value,list):return [original13(v)for v in value]
  return value
 need(len(original_rows)==len(supplemented_rows)==1428 and original13(supplemented_rows)==original_rows,"all original reference fields and complete1428 observations unchanged")
 actual=json.loads(read(D/"native-composed1313-v3/report.json"));pure=json.loads(read(D/"pure-composed1313-v3/report.json"));model=json.loads(read(D/"model-composed1313-v3/report.json"))
 want=dict(cases=1428,success=749,rejected=679,backward=214,identity=490,copies=259,frames=36630,owner_reads=87725)
 need(actual["counts"]==pure["counts"]==want and actual["children"]==pure["children"]and actual["complete_physical_files_sha256"]==pure["complete_physical_files_sha256"],"all original native and pure results")
 need(actual["source_sha256"]==pure["source_sha256"]==model["source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"and actual["native_sha256"]==pure["native_sha256"]=="2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877","one exact source/image")
 need(model["cases"]==1428 and model["failures"]==0 and model["counts"]=={k:want[k]for k in("success","rejected","backward","identity","copies")}and model["frames"]==33814,"complete independent HIA model")
 jobs=[("source-v1","1a2678cbee1-10ced-b1a4",True,False),("reference-v1","1a2678040da-10ced-b122",True,True),("reference15-v2","1a2679ddad6-10ced-b2b4",True,True),("model-v1","1a26796ce0b-10ced-b239",False,False),("native-composed1313-v2","1a267b75736-10ced-b3fa",False,False),("native-composed1313-v3","1a267bca853-10ced-b446",True,False),("pure-composed1313-v3","1a267bf4301-10ced-b46f",True,False),("model-composed1313-v3","1a267bd46cd-10ced-b451",True,False)]
 checked=[]
 for sub,job,success,warning in jobs:
  st,out=authority(D/sub/"actual-authority-raw-v1.json",job,success,warning);checked.append(dict(directory=sub,job_id=job,state=st["state"],exit_code=st["exit_code"],stdout_bytes=out["stdout"]["size"],stderr_bytes=out["stderr"]["size"]))
  if sub in("native-composed1313-v3","pure-composed1313-v3"):need(json.loads(out["stdout"]["text"].splitlines()[-1])==json.loads(read(D/sub/"report.json")),"full report emitted by actual process")
 source=read(S/"aggregate.hepta");proof=json.loads(read(S/"whole-source-derivation.json"))
 before=read(S/"before/command.hepta");after=read(S/"after/command.hepta");suffix=b"".join(read(S/"added"/(n+".hepta"))for n in proof["appended_functions_in_order"])
 need(source.endswith(suffix)and source.count(after)==1,"whole component exact suffix and changed body")
 parent=source[:-len(suffix)].replace(after,before,1);need(parent==read(S/"complete-parent.hepta")and sha(parent)=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79","complete original1300 recovered")
 combined=B/"integrated-memory-formats1313-draft-v1/source-v1/aggregate.hepta";whole=read(combined,actual["source_sha256"])
 for name in proof["appended_functions_in_order"]:
  if name!="contiguous_memory_format_previous_command":need(whole.count(read(S/"added"/(name+".hepta")))==1,"every complete actual145 mathematical kernel preserved")
 external(S/"aggregate.hepta","standalone complete source reconstructs from published3b plus included whole bodies/derivation")
 external(S/"complete-parent.hepta","published3b parent; no aggregate duplication")
 external(combined,"complete combined1313 source separately published in ebc061c21cc9bf9e7f8e6fda808b3b85cc0d0d22")
 cold=B/"integrated-memory-formats1313-draft-v1/native-build-v1/cold"
 external(cold/"heptatorch","same-source native image separately published with original26 objects and build")
 external(cold/"build.json","original same-source build separately published")
 for qname in("tensor_memory_format_contiguous","tensor_memory_format_contiguous_reference15_v2","tensor_memory_format_contiguous_qualification_v2","tensor_memory_format_contiguous_qualification_v3"):small_tree(T/qname,"tools/current_runtime/"+qname)
 for name in("added","before","after","helper-origins","helper-derived"):small_tree(S/name,"tools/current_runtime/tensor_memory_format_contiguous_source_v1/"+name)
 for name in("source-contract.json","whole-source-derivation.json","build.py","owners.hepta","step_impl.hepta"):select(S/name,"production","tools/current_runtime/tensor_memory_format_contiguous_source_v1/"+name)
 for name in("report.json","all-function-ssa.json","integrity-controls.json","input-inventory.json","actual-authority-raw-v1.json"):select(S/name,"source-evidence",E+"/source/"+name if(S/name).stat().st_size<=65536 else None)
 for p in sorted(C.iterdir()):
  if p.is_file()and p.suffix in(".py",".json")and ("contiguous" in p.name)and ("is-contiguous"not in p.name)and not p.name.startswith("runtime-validation-"):
   select(p,"program",E+"/programs/"+p.name if p.stat().st_size<=65536 else None)
 for sub in("reference-v1","reference15-v2","gate15-preparation-v2","framework-source-controls-v2","composed1313-execution-preparation-v2","bootstrap-preparation-v3"):
  root=D/sub;need(root.is_dir(),"complete required reference/control "+sub)
  for p in sorted(root.rglob("*")):
   if p.is_file():
    rel=p.relative_to(root).as_posix()
    if p.suffix in(".json",".jsonl",".txt",".py",".sha256")or p.name in("stdout","stderr"):
     select(p,"reference-or-control",E+"/"+sub+"/"+rel if p.stat().st_size<=65536 and "/"not in rel and p.suffix!=".jsonl"else None)
 for sub in("native-build-v1","model-v1"):
  root=D/sub
  for p in sorted(root.iterdir()):
   if p.is_file()and p.suffix in(".json",".py"):
    select(p,"historical-evidence",E+"/history/"+sub+"/"+p.name if p.stat().st_size<=65536 else None)
 select(D/"native-build-v1/cold/build.json","historical-build",E+"/history/standalone1306-build.json")
 # Preserve the first old decoder failure completely; the other full failed case logs remain external.
 first=D/"model-v1/case-0000"
 for p in sorted(first.rglob("*")):
  if p.is_file():select(p,"old-decoder-first-failure",E+"/history/model-v1/case-0000/"+p.relative_to(first).as_posix()if p.stat().st_size<=65536 and p.suffix in(".json",".jsonl")else None)
 firstfail=json.loads(read(first/"failure.json"));oldowner=firstfail["last_owner"]
 oldpacked=D/"model-v1"/oldowner["path"];select(oldpacked,"old-decoder-first-failure")
 for p in sorted((D/"native-composed1313-v2").rglob("*")):
  if p.is_file():select(p,"old-empty-page-native-failure",E+"/history/native-composed1313-v2/"+p.relative_to(D/"native-composed1313-v2").as_posix()if p.stat().st_size<=65536 and p.suffix==".json"else None)
 setup=0
 for sub in("native-composed1313-v3","pure-composed1313-v3","model-composed1313-v3"):
  root=D/sub
  for p in sorted(root.iterdir()):
   if p.is_file()and p.suffix in(".json",".py"):select(p,"actual-result",E+"/"+sub+"/"+p.name if p.stat().st_size<=65536 and p.name not in("owner-cas.json","input-inventory.json")else None)
  if sub!="model-composed1313-v3":
   wr=list(sorted((root/"worker-results").glob("*.json")));need(len(wr)==34,"complete34 worker reports")
   for p in wr:
    row=json.loads(select(p,"complete-worker-report"));need(row["initialization"]["setup_frames"]==3 and row["initialization"]["cases"]==row["initialization"]["backward"]==0 and row["baseline"]["live_objects"]==[0,1,0,0,0,1,0,0]and row["baseline"]["valid_descriptors"]==0,"setup contributes no case/backward and leaves only descriptor-page owners")
    if sub=="native-composed1313-v3":setup+=3
   if sub=="native-composed1313-v3":
    census=json.loads(read(root/"complete-physical-files.json",actual["complete_physical_files_sha256"]))
    actual_paths={p.relative_to(root).as_posix()for p in(root/"children").rglob("*")if p.is_file()}
    need(actual_paths=={r["path"]for r in census},"entire actual child file census")
    for row in census:
     p=root/row["path"];raw=read(p,row["sha256"]);need(len(raw)==row["bytes"]and WATCH[str(p)]["mode"]==row["mode"],"all native original bytes/modes still exact")
     if p.suffix==".json":select(p,"complete-native-metadata")
     else:external(p,"complete native raw frame/Owner record retained on host; not in this selected code/report package",row)
  else:
   cases=list(sorted(root.glob("case-*")));need(len(cases)==1428,"entire model case denominator")
   for case in cases:
    select(case/"report.json","complete-model-case-report");select(case/"expected.json","complete-fixed-case-reference")
    external(case/"frames.jsonl","complete direct-entry frames retained externally")
   cas=json.loads(read(root/"owner-cas.json"))
   for row in cas.values():
    p=root/row["path"];raw=read(p,row["packed_sha256"]);need(len(raw)==row["packed_bytes"],"whole model packed Owner custody")
    external(p,"full model Owner CAS retained externally",dict(bytes=len(raw),sha256=sha(raw),mode=WATCH[str(p)]["mode"]))
 need(setup==102,"exact34 times3 setup frames excluded from1428/214")
 # All selected original modes and full bytes have a content-addressed portable archive.
 members=sorted(SELECTED.values(),key=lambda r:r["restored_path"]);need(sum(r["bytes"]for r in CAS.values())<=256*1024*1024,"bounded metadata/source archive")
 member_bytes=enc(dict(schema="heptatorch.contiguous145.selected-originals.v1",members=members,cas=[dict(sha256=h,bytes=r["bytes"])for h,r in sorted(CAS.items())]))
 put(PUB/"selected-members.json",member_bytes)
 archive=PUB/"selected-code-reference-reports.cas.tar.xz"
 with tarfile.open(archive,"w:xz",format=tarfile.USTAR_FORMAT,preset=6)as tf:
  for name,raw in[("members.json",member_bytes)]+[("cas/"+h,Path(row["path"]).read_bytes())for h,row in sorted(CAS.items())]:
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o444;info.uid=info.gid=0;info.mtime=0;tf.addfile(info,io.BytesIO(raw))
 rawarchive=archive.read_bytes();encoded=base64.b64encode(rawarchive)
 payload(E+"/archive/selected-code-reference-reports.cas.tar.xz.base64",encoded,"portable-selected-evidence")
 archive_index=dict(schema="heptatorch.contiguous145.selected-cas-archive.v1",encoding="base64",archive_bytes=len(rawarchive),archive_sha256=sha(rawarchive),encoded_bytes=len(encoded),encoded_sha256=sha(encoded),members_sha256=sha(member_bytes),selected_members=len(members),unique_cas=len(CAS),logical_selected_bytes=sum(r["bytes"]for r in members),unique_bytes=sum(r["bytes"]for r in CAS.values()),large_native_raw_not_included=True,model_raw_not_included=True,combined95b_aggregate_not_copied=True)
 payload(E+"/archive/index.json",enc(archive_index),"archive-index")
 restorer="#!/usr/bin/env python3\n\"\"\"Restore only this package's complete selected source/reference/report originals.\"\"\"\nfrom pathlib import Path,PurePosixPath\nimport argparse,base64,hashlib,io,json,os,tarfile\ndef sha(b):return hashlib.sha256(b).hexdigest()\ndef need(x,m):\n if not x:raise AssertionError(m)\ndef main(a):\n index=json.loads(a.index.read_bytes());encoded=a.archive.read_bytes()\n need(len(encoded)==index[\"encoded_bytes\"]and sha(encoded)==index[\"encoded_sha256\"],\"whole encoded archive\")\n raw=base64.b64decode(encoded,validate=True);need(len(raw)==index[\"archive_bytes\"]and sha(raw)==index[\"archive_sha256\"],\"whole archive\")\n a.output.mkdir(parents=True,exist_ok=False)\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tf:\n  rows=tf.getmembers();names=[r.name for r in rows];need(len(names)==len(set(names))and all(r.isfile()and not PurePosixPath(r.name).is_absolute()and \"..\"not in PurePosixPath(r.name).parts for r in rows),\"exact safe regular archive members\")\n  mr=tf.extractfile(\"members.json\").read();need(sha(mr)==index[\"members_sha256\"],\"complete members\")\n  members=json.loads(mr);wanted={\"members.json\"}|{\"cas/\"+r[\"sha256\"]for r in members[\"cas\"]};need(set(names)==wanted,\"complete archive census\")\n  cas={}\n  for r in members[\"cas\"]:\n   b=tf.extractfile(\"cas/\"+r[\"sha256\"]).read();need(len(b)==r[\"bytes\"]and sha(b)==r[\"sha256\"],\"complete CAS bytes\");cas[r[\"sha256\"]]=b\n  for r in members[\"members\"]:\n   rel=PurePosixPath(r[\"restored_path\"]);need(not rel.is_absolute()and \"..\"not in rel.parts,\"safe restored path\")\n   p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True)\n   with p.open(\"xb\")as f:f.write(cas[r[\"sha256\"]])\n   os.chmod(p,r[\"mode\"]);need(p.stat().st_size==r[\"bytes\"]and sha(p.read_bytes())==r[\"sha256\"]and p.stat().st_mode&0o7777==r[\"mode\"],\"restored full bytes/mode\")\n print(json.dumps(dict(status=\"PASS_ALL_SELECTED_ORIGINALS_RESTORED\",members=len(members[\"members\"]),logical_bytes=sum(r[\"bytes\"]for r in members[\"members\"]),large_native_raw_included=False)),flush=True)\nif __name__==\"__main__\":\n p=argparse.ArgumentParser();p.add_argument(\"--archive\",type=Path,required=True);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True);main(p.parse_args())\n";
 payload(E+"/restore_selected.py",restorer.encode(),"restorer")
 result=subprocess.run([str(PURE),"-I","-S","-B",str(PAY/E/"restore_selected.py"),"--archive",str(PAY/E/"archive/selected-code-reference-reports.cas.tar.xz.base64"),"--index",str(PAY/E/"archive/index.json"),"--output",str(PUB/"restored-selected")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False,env={})
 put(PUB/"restore.stdout",result.stdout);put(PUB/"restore.stderr",result.stderr);need(result.returncode==0 and result.stderr==b"","actual complete selected restore")
 for row in members:
  restored=PUB/"restored-selected"/row["restored_path"];need(restored.read_bytes()==read(Path(row["original_path"]),row["sha256"])and stat.S_IMODE(restored.stat().st_mode)==row["mode"],"every restored member matches live frozen original full bytes/mode")
 restore_report=json.loads(result.stdout);payload(E+"/selected-restore-report.json",enc(restore_report),"actual-restore-report")
 # The full external byte index is retained in the selected package without duplicating raw evidence.
 ext=enc(dict(schema="heptatorch.contiguous145.external-custody.v1",files=sorted(EXTERNAL.values(),key=lambda x:x["path"]),complete_native_file_census_sha256=actual["complete_physical_files_sha256"],parent_publication="ebc061c21cc9bf9e7f8e6fda808b3b85cc0d0d22",not_a_full_offline_native_record_bundle=True))
 payload(E+"/external-custody.json.zlib.base64",base64.b64encode(zlib.compress(ext,9)),"external-custody-index")
 payload(E+"/external-custody-index.json",enc(dict(codec="zlib+base64",raw_bytes=len(ext),raw_sha256=sha(ext),records=len(EXTERNAL),file="external-custody.json.zlib.base64")),"external-index")
 readme="""# Tensor.contiguous: opcode 145, complete fixed 1,428 cases

The combined 1,313-function source is `95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce`; the actual native image is `2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877`. Its complete aggregate, original 26 objects and separate cold-build evidence are dependencies published in commit `ebc061c21cc9bf9e7f8e6fda808b3b85cc0d0d22`. This package does not copy the combined aggregate.

## Actual results

The fixed Torch reference contains 1,428 cases. All 749 successes, 679 expected protocol refusals, 214 backward observations, 490 same-Tensor returns and 259 copies passed actual native execution (b446) and full pure replay (b46f). All 15 captured fields match, including view/base identity. The complete 36,630 native frames and 87,725 Owner reads were replayed; every worker result and the full physical-file census agree. The independent HIA model (b451) completed all 1,428 cases with zero failures and 33,814 direct-entry frames. The model does not establish OS growth or outer transaction semantics.

The supported method domain is ranks 0 through 4, six enumerated dtypes (F32, bool, int64, float64, float16 and bfloat16), and F32 autograd. Format 0 represents omitted/contiguous, 1 preserve, 2 channels_last, 3 channels_last_3d and 4 explicit None. Preserve succeeds only when the input is already C-contiguous; channels_last_3d is rejected in this rank-limited domain. This evidence does not cover the unrestricted PyTorch API.

## Frozen reference and failure history

All original 13 fields remain exactly unchanged in the independent 15-field reference supplement. The two additional fields, is_view and base_is_none, were measured with the fixed official Torch. The fixture performs actual detach opcode 19 before setting requires-grad and releases its temporary view. The combined source includes the separately verified typed-detach prerequisite.

The old 13-field HIA observer (b239) rejected 490 valid identity returns because its decoder accepted raw 1 but not the existing encoded multiple-reference form. Its complete failure report, original authority, first failing case and Owner remain preserved. The first native attempt (b3fa) completed its initial audit but stopped before case 0 because its counter assumed an allocated descriptor page. Its original one-frame evidence and full failure authority are included.

The v3 fixture creates and releases one ordinary F32 Tensor, then audits it before taking the baseline. These three setup frames per child, 102 in total, contribute zero cases and zero backward observations. The initial Owner and post-setup baseline show only the allocator descriptor-page Storage and kind-6 owner remain, with no live Tensor, Version, Saved or gradient object. The original counter and all case comparisons are unchanged.

## Package and external dependencies

All production programs, complete source/observer inverses, original failure authorities, current authorities and reports are included. The base64 CAS archive restores every selected source, reference and report file with its original hash and POSIX mode. The supplied restore_selected.py was actually executed, and every restored file was compared with the frozen original. It includes all 34 complete worker results from each native/pure run and all 1,428 model case reports and expected records.

Large native transport binaries, compressed Owner snapshots and model frame/Owner files remain on the host and are individually indexed by path, size, hash and mode. Their bytes are not included in this small increment. Runtime, compiler and official-wheel dependencies remain separately pinned. This package is not a complete offline runtime-record bundle.

The actual qualifier freshly rechecked the complete source ancestry, all three combined components, all 26 original compile products, stack/link evidence, and actual source/build process authority before both native execution and replay. Its frozen contract admits one independent cold build; the later separate rebuild does not alter that contract. Packaging did not repeat any reference, source gate, cold build or numerical run.
"""
 payload(E+"/README.md",readme.encode(),"documentation")
 payload(E+"/RESULTS.json",enc(dict(source_sha256=actual["source_sha256"],native_sha256=actual["native_sha256"],native_counts=want,setup_extra_frames=102,setup_cases=0,setup_backward=0,model_cases=1428,model_frames=33814,model_failures=0,actual_jobs=checked,large_raw_external_files=len(EXTERNAL),selected_archive=archive_index)),"results")
 # Final payload is entirely text; encoded CAS needs no separate unuploaded Git object.
 rows=[FILES[k]for k in sorted(FILES)];need(all((PAY/r["path"]).read_bytes().decode("utf-8")is not None for r in rows),"every full text payload")
 manifest=dict(schema="heptatorch.contiguous145.code-native-publication.v1",files=rows,selected_members=len(members),unique_cas=len(CAS),all_selected_original_bytes_and_modes_verified=True,full_native_model_raw_included=False,source_aggregate95b_included=False,parent_publication="ebc061c21cc9bf9e7f8e6fda808b3b85cc0d0d22",native_cases=1428,backward_observations=214,complete_native_and_pure_actual_pass=True)
 put(PUB/"manifest.json",enc(manifest))
 tree=[dict(path=r["path"],mode=r["mode"],type="blob",content=(PAY/r["path"]).read_text())for r in rows]
 treebytes=enc(tree);need(len(treebytes)<14*1024*1024,"bounded whole text tree under16MiB root decoder");put(PUB/"tree-entries.json",treebytes)
 for row in rows:
  raw=(PAY/row["path"]).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]and stat.S_IMODE((PAY/row["path"]).stat().st_mode)==row["original_mode"],"complete final payload readback")
 report=dict(status="PASS_CONTIGUOUS145_SELECTED_CODE_REFERENCE_ACTUAL_REPORTS_AND_RESTORE_ONLY",files=len(rows),production_files=sum(r["role"]=="production"for r in rows),payload_bytes=sum(r["bytes"]for r in rows),tree_bytes=len(treebytes),tree_sha256=sha(treebytes),manifest_sha256=sha((PUB/"manifest.json").read_bytes()),selected_members=len(members),selected_logical_bytes=sum(r["bytes"]for r in members),unique_cas=len(CAS),archive=archive_index,external_files=len(EXTERNAL),native_or_Torch_executed=False,original_actual_jobs=checked)
 put(PUB/"package-report.json",enc(report))
 # Exact original compression transport with only output root/spec list changed.
 origin=C/"prepare-publication-text-zlib-transport-v1.py";old=read(origin,"d218c6e20221366de8aee3b4ad734abe749dc0f36df771fcaacb2837bdb01bcf").decode()
 oa='O=B/"publication-text-zlib-transport-v1"';na='O=B/"publication-contiguous145-composed1313-code-native-v2/transport"'
 lo=old.index("SPECS=[");hi=old.index("\ndef sha",lo);before_specs=old[lo:hi]
 specs=[("tree",PUB/"tree-entries.json"),("manifest",PUB/"manifest.json"),("report",PUB/"package-report.json")]
 after_specs="SPECS=[\n"+",\n".join("(%r,Path(%r),%d,%r)"%(name,str(p),p.stat().st_size,sha(p.read_bytes()))for name,p in specs)+"]\n"
 derived=old.replace(oa,na,1).replace(before_specs,after_specs,1);need(derived.replace(after_specs,before_specs,1).replace(na,oa,1)==old,"entire original transport source inverse")
 tp=PUB/"prepare-text-transport.py";put(tp,derived.encode());put(PUB/"transport-complete-derivation.json",enc(dict(original_path=str(origin),original_sha256=sha(old.encode()),derived_sha256=sha(derived.encode()),edits=[dict(before=oa,after=na,count=1),dict(before=before_specs,after=after_specs,count=1)],whole_original_inverse=True)))
 tr=subprocess.run([str(PURE),"-I","-S","-B",str(tp)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,env={},check=False)
 put(PUB/"transport.stdout",tr.stdout);put(PUB/"transport.stderr",tr.stderr);need(tr.returncode==0 and tr.stderr==b"","complete original text transport")
 print(json.dumps(dict(status=report["status"],files=len(rows),production_files=report["production_files"],selected_members=len(members),payload_bytes=report["payload_bytes"],manifest_sha256=report["manifest_sha256"],tree_sha256=report["tree_sha256"],package_report_sha256=sha((PUB/"package-report.json").read_bytes()),transport_report_sha256=sha((PUB/"transport/report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":main()

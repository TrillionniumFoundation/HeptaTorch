#!/usr/bin/env python3
"""Read-only selection of frozen145 source/reference/results, portable CAS and full restore verification."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
D=B/"tensor-contiguous-memory-format-draft-v1";S=B/"is-set-to1317-draft-v1/source-v1";N=B/"contiguous145-is-set-to1317-qualification-v1";QNEW=T/"tensor_memory_format_contiguous_qualification1317_v1"
PUB=B/"publication-contiguous145-is-set-to1317-code-native-v2";PAY=PUB/"payload"
E="evidence/contiguous145-is-set-to1317-code-native-20261212"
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
def authority(p,pin,job):
 a=json.loads(read(p,pin))
 def tool(v):
  need(isinstance(v,dict)and v.get("isError")is False,"actual original successful tool object")
  rows=[r["text"]for r in v["content"]if r["type"]=="text"];need(len(rows)==1,"one complete original tool JSON")
  result=json.loads(rows[0])
  if v.get("structuredContent")is not None:need(v["structuredContent"]==result,"raw and structured actual authority match")
  return result
 st=tool(a["status"]);out=tool(a["output"])
 need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual original successful terminal")
 for stream in("stdout","stderr"):
  r=out[stream];raw=bytes.fromhex(r["bytes_hex"]);need(r["offset"]==0 and r["eof"]is True and r["size"]==r["next_offset"]==len(raw)and raw==r["text"].encode(),"full original output bytes")
  need(st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"]==len(raw)and st["log_synced"][stream]is True and st["log_truncated"][stream]is False and st["log_errors"][stream]is None,"full durable streams")
 need(out["stderr"]["size"]==0,"empty original error stream")
 return st,out
def inverse(original,derived,edits):
 forward=original
 for e in edits:
  a=e["before"].encode();b=e["after"].encode();need(forward.count(a)==e["count"],"full forward edit count");forward=forward.replace(a,b,e["count"])
 need(forward==derived,"complete forward file")
 reverse=derived
 for e in reversed(edits):
  a=e["before"].encode();b=e["after"].encode();need(reverse.count(b)==e["count"],"full inverse edit count");reverse=reverse.replace(b,a,e["count"])
 need(reverse==original,"complete original bytes")
def main(args):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated packaging only")
 deriv=json.loads(read(C/"package-contiguous145-is-set-to1317-code-native-v2-derivation.json"))
 own=read(Path(__file__),deriv["derived_sha256"]);original=read(Path(deriv["original_path"]),deriv["original_sha256"]);inverse(original,own,deriv["edits"])
 prior=json.loads(read(C/"package-contiguous145-is-set-to1317-code-native-v1-derivation.json","695484b32ded3f8052b4590a1a0686b5187f87be386a7bff2e755f8662002237"))
 need(prior["derived_sha256"]==sha(original),"exact earlier unexecuted publisher draft");inverse(read(Path(prior["original_path"]),prior["original_sha256"]),original,prior["edits"])
 for h in(args.model_report_sha256,args.model_authority_sha256):need(len(h)==64 and all(c in"0123456789abcdef"for c in h),"explicit actual model pins")
 PUB.mkdir(parents=True,exist_ok=False);PAY.mkdir();(PUB/"cas").mkdir()
 candidate_source="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79";native_sha="f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"
 contract=json.loads(read(QNEW/"execution-contract.json","284d9acef0cc4a565e63a7a55996763a77535aa9fab090d2beba9d3c529d7b50"))
 need(contract["candidate"]["source_sha256"]==candidate_source and contract["candidate"]["native_sha256"]==native_sha and contract["candidate"]["functions"]==1317,"fixed actual1317 execution contract")
 for name,pin in contract["local_inputs"].items():read(QNEW/name,pin)
 bind=json.loads(read(QNEW/"binding-derivation.json",contract["local_inputs"]["binding-derivation.json"]))
 for name,row in bind["files"].items():inverse(read(Path(row["origin"]),row["original_sha256"]),read(QNEW/name,row["derived_sha256"]),row["edits"])
 for key in("model","framework"):
  row=bind[key];inverse(read(Path(row["origin"]),row["original_sha256"]),read(Path(row["derived_path"]),row["derived_sha256"]),row["edits"])
 cd=json.loads(read(QNEW/"execution-contract-derivation.json"));inverse(read(Path(cd["origin"]),cd["original_sha256"]),read(Path(cd["derived_path"]),cd["derived_sha256"]),cd["edits"])
 oldq=T/"tensor_memory_format_contiguous_qualification_v3"
 for name in("qualify.py","gate.py","owner_decoder.py","input-contract.json","derivation.json","bootstrap-derivation.json"):need(read(QNEW/name)==read(oldq/name),"entire original mathematical/replay/reference program unchanged "+name)
 actual=json.loads(read(N/"native-v1/report.json","6b98d006b2454a4253b753339f114e02afe975d23df1bb9c99e0021e121037c1"))
 pure=json.loads(read(N/"pure-v1/report.json","c150be650c834f1c4fbb5d0dbd2c763a61aeab34b6c655d8e505ac5de0853058"))
 model=json.loads(read(N/"model-v1/report.json",args.model_report_sha256))
 need(actual["status"]=="PASS_CONTIGUOUS145_ALL_FIXED1428_NATIVE"and pure["status"]=="PASS_CONTIGUOUS145_ALL_FIXED1428_PURE_READBACK"and model["status"]=="PASS_CONTIGUOUS145_COMPLETE_FIXED1428_HIA_MODEL","actual complete three modes succeeded")
 want=dict(cases=1428,success=749,rejected=679,backward=214,identity=490,copies=259,frames=36630,owner_reads=87725)
 need(actual["counts"]==pure["counts"]==want and actual["children"]==pure["children"]and actual["complete_physical_files_sha256"]==pure["complete_physical_files_sha256"],"all whole native/pure outcomes and census")
 need(actual["source_sha256"]==pure["source_sha256"]==model["source_sha256"]==candidate_source and actual["native_sha256"]==pure["native_sha256"]==native_sha and actual["functions"]==pure["functions"]==model["functions"]==1317,"all same-source actual modes")
 need(actual["contract_sha256"]==pure["contract_sha256"]==sha(read(QNEW/"execution-contract.json"))and actual["parent_qualification_transferred"]is False and pure["parent_qualification_transferred"]is False,"no earlier qualification transferred")
 need(model["cases"]==1428 and model["failures"]==0 and model["counts"]=={k:want[k]for k in("success","rejected","backward","identity","copies")}and model["frames"]==33814,"all independent original model cases and comparisons")
 need(read(N/"native-v1/admission.json")==read(N/"pure-v1/admission.json")==read(N/"model-v1/admission.json"),"entire same-source physical admission identical")
 jobs=[
 ("source-preparation-v1","1a267f1aef2-10ced-b5c4","a5a7e1b32d23db657bfa0ea3bbb331dc6a5a622729729bbc542903ca974639e1"),
 ("native-v1","1a267f2e165-10ced-b5c9","c129ecc5dd2040a0c633db8a78ea0215812fc988584f3fcf1a4ab816f02817d7"),
 ("pure-v1","1a267f51023-10ced-b5dc","63176b717ce906e16658b36cd9d2d61a2dd7bd0f1bf8b785fae483d70456f205"),
 ("model-v1","1a267f3214a-10ced-b5cd",args.model_authority_sha256)]
 checked=[]
 for sub,job,pin in jobs:
  st,out=authority(N/sub/"actual-authority-raw-v1.json",pin,job);emitted=json.loads(out["stdout"]["text"].splitlines()[-1]);rraw=read(N/sub/"report.json");r=json.loads(rraw)
  if sub=="model-v1":need(emitted["report_sha256"]==sha(rraw)and emitted["status"]==r["status"]and emitted["cases"]==1428 and emitted["failures"]==0,"complete actual model report announced")
  else:need(emitted==r,"complete actual native/source/pure report emitted")
  checked.append(dict(directory=sub,job_id=job,state=st["state"],exit_code=st["exit_code"],stdout_bytes=out["stdout"]["size"],stderr_bytes=out["stderr"]["size"],authority_sha256=pin))
 original_rows=[json.loads(line)for line in select(D/"reference-v1/observations.jsonl","original-fixed-reference").splitlines()]
 supplemented_rows=[json.loads(line)for line in select(D/"reference15-v2/observations.jsonl","actual-reference15").splitlines()]
 def strip(value):
  if isinstance(value,dict):return{k:strip(v)for k,v in value.items()if k not in("is_view","base_is_none")}
  if isinstance(value,list):return[strip(v)for v in value]
  return value
 need(len(original_rows)==len(supplemented_rows)==1428 and strip(supplemented_rows)==original_rows,"all original13 fields and complete1428 rows identical")
 for sub in("reference-v1","reference15-v2"):
  names=("report.json","actual-authority-raw-v1.json")if sub=="reference-v1"else("report.json","actual-authority-raw-v1.json","authoritative-terminal.json","authoritative-output.json")
  for name in names:
   p=D/sub/name;select(p,"fixed-reference-custody",E+"/reference/"+sub+"/"+name)
 select(D/"reference15-v2/original13-complete-comparison.json","fixed-reference-custody",E+"/reference/original13-complete-comparison.json")
 small_tree(QNEW,"tools/current_runtime/tensor_memory_format_contiguous_qualification1317_v1")
 scripts=[
 C/"prepare-contiguous145-is-set-to1317-qualification-v1.py",
 C/"check-contiguous145-is-set-to1317-framework-v1.py",
 C/"model-contiguous-is-set-to1317-fixed1428-entry15-v1.py",
 C/"review-contiguous1317-admission-six-edits-nativeops-v1.json",
 C/"package-contiguous145-is-set-to1317-code-native-v1.py",C/"package-contiguous145-is-set-to1317-code-native-v1-derivation.json",
 Path(__file__),C/"package-contiguous145-is-set-to1317-code-native-v2-derivation.json"]
 for p in scripts:select(p,"program",E+"/programs/"+p.name)
 for role in("preparation","native1428","model1428","pure1428"):
  for suffix in("intent.json","actual-launch.json"):
   p=C/("contiguous145-is-set-to1317-"+role+"-v1-"+suffix);select(p,"actual-launch",E+"/launches/"+p.name)
 for sub in("source-preparation-v1","framework-source-controls-v1"):
  for p in sorted((N/sub).rglob("*")):
   if p.is_file():select(p,"actual-source-evidence",E+"/"+sub+"/"+p.relative_to(N/sub).as_posix()if p.stat().st_size<=262144 else None)
 for sub in("native-v1","pure-v1","model-v1"):
  for p in sorted((N/sub).iterdir()):
   if p.is_file()and p.suffix in(".py",".json"):select(p,"actual-evidence",E+"/"+sub+"/"+p.name if p.stat().st_size<=262144 else None)
 # Keep both earlier observer failures as prior evidence, never rewritten into a1317 failure.
 for sub in("model-v1","native-composed1313-v2"):
  for name in("actual-authority-raw-v1.json","failure.json","failures.json"):
   p=D/sub/name
   if p.is_file():select(p,"prior-failure-evidence",E+"/history/"+sub+"/"+name if p.stat().st_size<=262144 else None)
 for p in(QNEW/"origin1313/execution-contract.json",oldq/"bootstrap-derivation.json"):select(p,"prior-source-inverse")
 source_contract=json.loads(read(S/"source-contract.json","69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a"))
 for name,pin in source_contract["local_inputs"].items():external(S/name,"new1317 production/source bytes remain separately pinned",dict(bytes=len(read(S/name,pin)),sha256=pin,mode=WATCH[str(S/name)]["mode"]))
 for p in(S/"source-contract.json",S/"report.json",S/"actual-authority-raw-v1.json"):select(p,"actual1317-source-custody",E+"/candidate-source/"+p.name)
 cold=B/"is-set-to1317-draft-v1/native-build-v1"
 for p in(cold/"report.json",cold/"actual-authority-raw-v1.json",cold/"cold/build.json",cold/"partition/manifest.json"):select(p,"actual1317-build-custody",E+"/candidate-build/"+p.name if p.name!="manifest.json"else E+"/candidate-build/partition-manifest.json")
 external(cold/"cold/heptatorch","actual1317 image outside this code/result increment")
 setup=0
 for sub in("native-v1","pure-v1"):
  root=N/sub;workers=sorted((root/"worker-results").glob("*.json"));need(len(workers)==34,"all34 complete worker results")
  for p in workers:
   row=json.loads(select(p,"whole-worker-result"));need(row["initialization"]["setup_frames"]==3 and row["initialization"]["cases"]==row["initialization"]["backward"]==0 and row["baseline"]["valid_descriptors"]==0 and row["baseline"]["live_objects"]==[0,1,0,0,0,1,0,0],"original initialized baseline only allocator objects")
   if sub=="native-v1":setup+=3
 root=N/"native-v1";census=json.loads(read(root/"complete-physical-files.json",actual["complete_physical_files_sha256"]))
 need({p.relative_to(root).as_posix()for p in(root/"children").rglob("*")if p.is_file()}=={r["path"]for r in census},"complete physical original child census")
 for row in census:
  p=root/row["path"];raw=read(p,row["sha256"]);need(len(raw)==row["bytes"]and WATCH[str(p)]["mode"]==row["mode"],"all native physical bytes/modes unchanged")
  if p.suffix==".json":select(p,"whole-native-metadata")
  else:external(p,"full native frame/Owner raw retained externally",row)
 root=N/"model-v1";cases=sorted(root.glob("case-*"));need(len(cases)==1428,"all1428 complete model cases")
 for case in cases:
  select(case/"report.json","complete-model-case-report");select(case/"expected.json","complete-fixed-case-reference");external(case/"frames.jsonl","complete actual entry model frames retained externally")
 for row in json.loads(read(root/"owner-cas.json")).values():
  p=root/row["path"];raw=read(p,row["packed_sha256"]);need(len(raw)==row["packed_bytes"],"complete actual model Owner CAS unchanged");external(p,"complete actual model Owner CAS retained externally")
 need(setup==102,"original3setup per34 children adds no cases/backward")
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
 archive_index=dict(schema="heptatorch.contiguous145.selected-cas-archive.v1",encoding="base64",archive_bytes=len(rawarchive),archive_sha256=sha(rawarchive),encoded_bytes=len(encoded),encoded_sha256=sha(encoded),members_sha256=sha(member_bytes),selected_members=len(members),unique_cas=len(CAS),logical_selected_bytes=sum(r["bytes"]for r in members),unique_bytes=sum(r["bytes"]for r in CAS.values()),large_native_raw_not_included=True,model_raw_not_included=True,candidate1317_aggregate_not_copied=True)
 payload(E+"/archive/index.json",enc(archive_index),"archive-index")
 restorer="#!/usr/bin/env python3\n\"\"\"Restore only this package's complete selected source/reference/report originals.\"\"\"\nfrom pathlib import Path,PurePosixPath\nimport argparse,base64,hashlib,io,json,os,tarfile\ndef sha(b):return hashlib.sha256(b).hexdigest()\ndef need(x,m):\n if not x:raise AssertionError(m)\ndef main(a):\n index=json.loads(a.index.read_bytes());encoded=a.archive.read_bytes()\n need(len(encoded)==index[\"encoded_bytes\"]and sha(encoded)==index[\"encoded_sha256\"],\"whole encoded archive\")\n raw=base64.b64decode(encoded,validate=True);need(len(raw)==index[\"archive_bytes\"]and sha(raw)==index[\"archive_sha256\"],\"whole archive\")\n a.output.mkdir(parents=True,exist_ok=False)\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tf:\n  rows=tf.getmembers();names=[r.name for r in rows];need(len(names)==len(set(names))and all(r.isfile()and not PurePosixPath(r.name).is_absolute()and \"..\"not in PurePosixPath(r.name).parts for r in rows),\"exact safe regular archive members\")\n  mr=tf.extractfile(\"members.json\").read();need(sha(mr)==index[\"members_sha256\"],\"complete members\")\n  members=json.loads(mr);wanted={\"members.json\"}|{\"cas/\"+r[\"sha256\"]for r in members[\"cas\"]};need(set(names)==wanted,\"complete archive census\")\n  cas={}\n  for r in members[\"cas\"]:\n   b=tf.extractfile(\"cas/\"+r[\"sha256\"]).read();need(len(b)==r[\"bytes\"]and sha(b)==r[\"sha256\"],\"complete CAS bytes\");cas[r[\"sha256\"]]=b\n  for r in members[\"members\"]:\n   rel=PurePosixPath(r[\"restored_path\"]);need(not rel.is_absolute()and \"..\"not in rel.parts,\"safe restored path\")\n   p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True)\n   with p.open(\"xb\")as f:f.write(cas[r[\"sha256\"]])\n   os.chmod(p,r[\"mode\"]);need(p.stat().st_size==r[\"bytes\"]and sha(p.read_bytes())==r[\"sha256\"]and p.stat().st_mode&0o7777==r[\"mode\"],\"restored full bytes/mode\")\n print(json.dumps(dict(status=\"PASS_ALL_SELECTED_ORIGINALS_RESTORED\",members=len(members[\"members\"]),logical_bytes=sum(r[\"bytes\"]for r in members[\"members\"]),large_native_raw_included=False)),flush=True)\nif __name__==\"__main__\":\n p=argparse.ArgumentParser();p.add_argument(\"--archive\",type=Path,required=True);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True);main(p.parse_args())\n";
 payload(E+"/restore_selected.py",restorer.encode(),"restorer")
 result=subprocess.run([str(PURE),"-I","-S","-B",str(PAY/E/"restore_selected.py"),"--archive",str(PAY/E/"archive/selected-code-reference-reports.cas.tar.xz.base64"),"--index",str(PAY/E/"archive/index.json"),"--output",str(PUB/"restored-selected")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False,env={})
 put(PUB/"restore.stdout",result.stdout);put(PUB/"restore.stderr",result.stderr);need(result.returncode==0 and result.stderr==b"","actual complete selected restore")
 for row in members:
  restored=PUB/"restored-selected"/row["restored_path"];need(restored.read_bytes()==read(Path(row["original_path"]),row["sha256"])and stat.S_IMODE(restored.stat().st_mode)==row["mode"],"every restored member matches live frozen original full bytes/mode")
 restore_report=json.loads(result.stdout);payload(E+"/selected-restore-report.json",enc(restore_report),"actual-restore-report")
 # The full external byte index is retained in the selected package without duplicating raw evidence.
 ext=enc(dict(schema="heptatorch.contiguous145.external-custody.v1",files=sorted(EXTERNAL.values(),key=lambda x:x["path"]),complete_native_file_census_sha256=actual["complete_physical_files_sha256"],candidate_source_sha256=actual["source_sha256"],not_a_full_offline_native_record_bundle=True))
 payload(E+"/external-custody.json.zlib.base64",base64.b64encode(zlib.compress(ext,9)),"external-custody-index")
 payload(E+"/external-custody-index.json",enc(dict(codec="zlib+base64",raw_bytes=len(ext),raw_sha256=sha(ext),records=len(EXTERNAL),file="external-custody.json.zlib.base64")),"external-index")
 readme="""# Tensor.contiguous on the independent 1,317-function candidate

The exact candidate is f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79. Its actual image is f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71. This increment qualifies opcode145 on that source and image. It does not transfer results from the earlier1313 image or claim qualification of the new146 query.

The complete original1428 cases passed independent native b5c9 and full pure replay b5dc:749 successes,679 expected rejections,214 backward observations,490 same-Tensor returns and259 copies. All15 independently measured reference fields,36,630 native frames,87,725 Owner reads,34 full worker results and the whole physical-file census match. The independent complete HIA model b5cd passed all1428 with33,814 direct-entry frames and zero failures. The HIA model does not establish OS growth or the outer transaction wrapper; these remain distinct from actual native observations.

## Complete source and observer provenance

The entire qualifier, numerical gate, Owner decoder, fixed reference and setup fixture are byte-identical to the frozen1313 versions. The model changes exactly its qualifier directory. Six explicit admission edits extend the complete source chain through1317 back to the original1313 composition. All original physical26-object, stack, link, compiler/ELF and process-authority checks remain byte-identical. The old framework's35 authority refusals and actual positive receipt were executed in the new binding. The packet includes all complete original/derived files and literal inverses.

The source contract binds one actual independent1317 cold build. No new cold, Torch reference or parent numerical run was performed for this admission. Each model/native/pure mode independently re-executed the source/build/reference admission. The native and pure admissions are entirely equal.

The fixed method domain remains ranks0..4, the enumerated F32/bool/int64/F64/float16/bfloat16 dtypes and F32 autograd, with the same original memory-format/None refusal behavior. The102 explicit allocator-setup frames contribute zero cases and zero backward observations. Prior b239 decoder and b3fa empty-page fixture failures remain prior evidence; neither their observations nor production sources were changed.

## Included and external bytes

All new production and execution programs, complete source inverses, actual reports/authorities, full worker reports, all model case reports/expected rows and both full fixed reference files are in the selected CAS archive. restore_selected.py was actually run and every restored byte and POSIX mode was compared with its frozen original.

The complete1317 aggregate, independent cold image and large native/model frame/Owner binaries are not duplicated here. They remain explicit external dependencies with exact path/size/hash/mode entries and actual-source/build custody. This is a source/result increment, not an entirely offline runtime-record bundle. It preserves the full reference and failure boundaries without claiming the unrestricted PyTorch API.
"""
 payload(E+"/README.md",readme.encode(),"documentation")
 payload(E+"/RESULTS.json",enc(dict(source_sha256=actual["source_sha256"],native_sha256=actual["native_sha256"],native_counts=want,setup_extra_frames=102,setup_cases=0,setup_backward=0,model_cases=1428,model_frames=33814,model_failures=0,actual_jobs=checked,large_raw_external_files=len(EXTERNAL),selected_archive=archive_index)),"results")
 # Final payload is entirely text; encoded CAS needs no separate unuploaded Git object.
 rows=[FILES[k]for k in sorted(FILES)];need(all((PAY/r["path"]).read_bytes().decode("utf-8")is not None for r in rows),"every full text payload")
 manifest=dict(schema="heptatorch.contiguous145.code-native-publication.v1",files=rows,selected_members=len(members),unique_cas=len(CAS),all_selected_original_bytes_and_modes_verified=True,full_native_model_raw_included=False,source_aggregate1317_included=False,candidate_source_sha256=actual["source_sha256"],native_cases=1428,backward_observations=214,complete_native_and_pure_actual_pass=True)
 put(PUB/"manifest.json",enc(manifest))
 tree=[dict(path=r["path"],mode=r["mode"],type="blob",content=(PAY/r["path"]).read_text())for r in rows]
 treebytes=enc(tree);need(len(treebytes)<14*1024*1024,"bounded whole text tree under16MiB root decoder");put(PUB/"tree-entries.json",treebytes)
 for row in rows:
  raw=(PAY/row["path"]).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]and stat.S_IMODE((PAY/row["path"]).stat().st_mode)==row["original_mode"],"complete final payload readback")
 report=dict(status="PASS_CONTIGUOUS145_IS_SET_TO1317_SELECTED_CODE_REFERENCE_ACTUAL_REPORTS_AND_RESTORE_ONLY",files=len(rows),production_files=sum(r["role"]=="production"for r in rows),payload_bytes=sum(r["bytes"]for r in rows),tree_bytes=len(treebytes),tree_sha256=sha(treebytes),manifest_sha256=sha((PUB/"manifest.json").read_bytes()),selected_members=len(members),selected_logical_bytes=sum(r["bytes"]for r in members),unique_cas=len(CAS),archive=archive_index,external_files=len(EXTERNAL),native_or_Torch_executed=False,original_actual_jobs=checked)
 put(PUB/"package-report.json",enc(report))
 # Exact original compression transport with only output root/spec list changed.
 origin=C/"prepare-publication-text-zlib-transport-v1.py";old=read(origin,"d218c6e20221366de8aee3b4ad734abe749dc0f36df771fcaacb2837bdb01bcf").decode()
 oa='O=B/"publication-text-zlib-transport-v1"';na='O=B/"publication-contiguous145-is-set-to1317-code-native-v2/transport"'
 lo=old.index("SPECS=[");hi=old.index("\ndef sha",lo);before_specs=old[lo:hi]
 specs=[("tree",PUB/"tree-entries.json"),("manifest",PUB/"manifest.json"),("report",PUB/"package-report.json")]
 after_specs="SPECS=[\n"+",\n".join("(%r,Path(%r),%d,%r)"%(name,str(p),p.stat().st_size,sha(p.read_bytes()))for name,p in specs)+"]\n"
 derived=old.replace(oa,na,1).replace(before_specs,after_specs,1);need(derived.replace(after_specs,before_specs,1).replace(na,oa,1)==old,"entire original transport source inverse")
 tp=PUB/"prepare-text-transport.py";put(tp,derived.encode());put(PUB/"transport-complete-derivation.json",enc(dict(original_path=str(origin),original_sha256=sha(old.encode()),derived_sha256=sha(derived.encode()),edits=[dict(before=oa,after=na,count=1),dict(before=before_specs,after=after_specs,count=1)],whole_original_inverse=True)))
 tr=subprocess.run([str(PURE),"-I","-S","-B",str(tp)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,env={},check=False)
 put(PUB/"transport.stdout",tr.stdout);put(PUB/"transport.stderr",tr.stderr);need(tr.returncode==0 and tr.stderr==b"","complete original text transport")
 print(json.dumps(dict(status=report["status"],files=len(rows),production_files=report["production_files"],selected_members=len(members),payload_bytes=report["payload_bytes"],manifest_sha256=report["manifest_sha256"],tree_sha256=report["tree_sha256"],package_report_sha256=sha((PUB/"package-report.json").read_bytes()),transport_report_sha256=sha((PUB/"transport/report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--model-report-sha256",required=True);p.add_argument("--model-authority-sha256",required=True);main(p.parse_args())

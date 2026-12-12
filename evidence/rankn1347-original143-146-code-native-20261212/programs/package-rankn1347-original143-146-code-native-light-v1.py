#!/usr/bin/env python3
"""Publish completed original143--146 code and complete evidence indices; no qualification is executed."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
S=B/"tensor-rankn-geometry-draft-v1/source-v2"
PUB=B/"publication-rankn1347-original143-146-code-native-light-v1";PAY=PUB/"payload"
E="evidence/rankn1347-original143-146-code-native-20261212"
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
 if str(p)not in SELECTED:SELECTED[str(p)]=dict(original_path=str(p),restored_path=rid,bytes=len(raw),sha256=sha(raw),mode=meta["mode"],role=role)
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

RESTORER="#!/usr/bin/env python3\n\"\"\"Reassemble the pinned selected archive and restore every selected original.\"\"\"\nfrom pathlib import Path,PurePosixPath\nimport argparse,hashlib,io,json,os,tarfile\ndef sha(b):return hashlib.sha256(b).hexdigest()\ndef need(v,m):\n if not v:raise AssertionError(m)\ndef main(a):\n index=json.loads(a.index.read_bytes());parts=[]\n for r in index[\"parts\"]:\n  p=a.parts/Path(r[\"path\"]).name;b=p.read_bytes()\n  need(len(b)==r[\"bytes\"]and sha(b)==r[\"sha256\"],\"complete original archive part\");parts.append(b)\n raw=b\"\".join(parts);need(len(raw)==index[\"archive_bytes\"]and sha(raw)==index[\"archive_sha256\"],\"complete selected archive\")\n a.output.mkdir(parents=True,exist_ok=False)\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tf:\n  entries=tf.getmembers();names=[r.name for r in entries]\n  need(len(names)==len(set(names))and all(r.isfile()and not PurePosixPath(r.name).is_absolute()and \"..\"not in PurePosixPath(r.name).parts for r in entries),\"exact regular safe archive census\")\n  mr=tf.extractfile(\"members.json\").read();need(sha(mr)==index[\"members_sha256\"],\"complete original member index\")\n  manifest=json.loads(mr);need(set(names)=={\"members.json\"}|{\"cas/\"+r[\"sha256\"]for r in manifest[\"cas\"]},\"no extra or missing CAS member\")\n  data={}\n  for r in manifest[\"cas\"]:\n   b=tf.extractfile(\"cas/\"+r[\"sha256\"]).read();need(len(b)==r[\"bytes\"]and sha(b)==r[\"sha256\"],\"complete original CAS\")\n   data[r[\"sha256\"]]=b\n  for r in manifest[\"members\"]:\n   rel=PurePosixPath(r[\"restored_path\"]);need(not rel.is_absolute()and \"..\"not in rel.parts,\"safe original restore path\")\n   p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True)\n   with p.open(\"xb\")as f:f.write(data[r[\"sha256\"]])\n   os.chmod(p,r[\"mode\"]);b=p.read_bytes()\n   need(len(b)==r[\"bytes\"]and sha(b)==r[\"sha256\"]and p.stat().st_mode&0o7777==r[\"mode\"],\"complete restored bytes and POSIX mode\")\n print(json.dumps(dict(status=\"PASS_ALL_SELECTED_ORIGINALS_RESTORED\",members=len(manifest[\"members\"]),logical_bytes=sum(r[\"bytes\"]for r in manifest[\"members\"]),full_native_model_raw_included=False)),flush=True)\nif __name__==\"__main__\":\n p=argparse.ArgumentParser();p.add_argument(\"--parts\",type=Path,required=True);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True);main(p.parse_args())\n"

def actual_record(path,pin,job,report_path,report_pin,exit_code=0):
 raw=read(path,pin);a=json.loads(raw)
 def tool(x):
  need(isinstance(x,dict)and x.get("isError")is False,"actual successful tool envelope")
  rows=[v["text"]for v in x["content"]if v["type"]=="text"];need(len(rows)==1,"one complete raw tool JSON")
  z=json.loads(rows[0])
  if x.get("structuredContent")is not None:need(x["structuredContent"]==z,"raw and structured authority equality")
  return z
 raw_text_jobs={
  "1a2686cd3ce-10ced-c07c":"731b90f0fdd03e5e85dc13bb26bf9ef818250712569c62e76951cf079340f57e",
  "1a2686d1a65-10ced-c089":"a14fdc6960e395932469616318fbe86ad37edfe405ec4681936c8a1b130d5045",
 }
 if job in raw_text_jobs:
  need(pin==raw_text_jobs[job]and a["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1"and a["job_id"]==job,"exact two frozen raw-text authority schemas")
  need(isinstance(a["status"],str)and isinstance(a["output"],str)and "terminal"not in a,"whole original raw process_status/process_read texts")
  s=json.loads(a["status"]);o=json.loads(a["output"]);keys=["status"]
 else:
  keys=[k for k in("status","terminal")if isinstance(a.get(k),dict)and "content"in a[k]]
  need(len(keys)==1,"one explicit terminal tool")
  s=tool(a[keys[0]]);o=tool(a["output"])
 need(s["job_id"]==o["job_id"]==job and s["exit_code"]==exit_code and s["state"]==("succeeded"if exit_code==0 else"failed")and s["output_complete"]is True and s["output_durable"]is True and s["terminal_publication_confirmed"]is True and s["timed_out"]is False and s["cancelled"]is False,"actual authoritative terminal and no retry")
 for k in("stdout","stderr"):
  x=o[k];b=bytes.fromhex(x["bytes_hex"])
  need(x["eof"]is True and x["offset"]==0 and x["size"]==x["next_offset"]==len(b)and b==x["text"].encode(),"complete raw process output")
  need(s["log_bytes"][k]["seen"]==s["log_bytes"][k]["stored"]==len(b)and s["log_truncated"][k]is False and s["log_synced"][k]is True and s["log_errors"][k]is None,"complete durable process streams")
 if exit_code==0:
  need(o["stderr"]["size"]==0,"original successful empty stderr")
  rraw=read(report_path,report_pin);r=json.loads(rraw);last=json.loads(o["stdout"]["text"].splitlines()[-1])
  need(last==r or(last.get("report_sha256")==sha(rraw)and last["status"]==r["status"]),"actual emitted complete report or exact full report hash")
 return dict(job_id=job,state=s["state"],exit_code=exit_code,stdout_bytes=o["stdout"]["size"],stderr_bytes=o["stderr"]["size"],authority_path=str(path),authority_sha256=sha(raw),terminal_field=keys[0])

def whole_inverse_records(q,k):
 d=json.loads(read(q/"rankn-binding-derivation.json"));checked=[]
 if k=="143":
  old=Path(d["original_directory"])
  for name,row in d["files"].items():
   a=read(old/name,row["before_sha256"]);b=read(q/name,row["after_sha256"])
   need(read(q/"origin-rankn"/name)==a,"entire pinned original copied")
   inverse(a,b,row["edits"]);checked.append(name)
  need(read(q/"gate.py")==read(old/"gate.py")and d["case_or_numerical_predicate_changes"]is False,"whole original clone numerical gate unchanged")
 elif k in("144","146"):
  a=read(Path(d["original_path"]),d["original_sha256"]);need(a==d["complete_original_qualifier"].encode(),"complete embedded original qualifier")
  need(read(Path(d["original_contract_path"]),d["original_contract_sha256"])==d["complete_original_contract"].encode(),"complete embedded original contract")
  inverse(a,read(q/"qualify.py",d["derived_sha256"]),d["edits"]);checked.append("qualify.py")
  if k=="146":
   m=d["model"];inverse(read(Path(m["original_path"]),m["original_sha256"]),read(q/"model.py",m["derived_sha256"]),m["edits"]);checked.append("model.py")
 else:
  for name,row in d["files"].items():
   inverse(read(Path(row["origin"]),row["original_sha256"]),read(q/name,row["derived_sha256"]),row["edits"]);checked.append(name)
  for key in("model","framework"):
   row=d[key];inverse(read(Path(row["origin"]),row["original_sha256"]),read(Path(row["derived_path"]),row["derived_sha256"]),row["edits"]);checked.append(key)
  old=T/"tensor_memory_format_contiguous_qualification1317_v1"
  need(d["unchanged"]==["qualify.py","gate.py","owner_decoder.py","input-contract.json","all1428 fixed reference rows and15 fields","749success/679reject/214backward/490identity/259copy","three setup frames excluded fromcase/backward counts","whole native and pure loops and complete dictionary/census equality","all7200 outer and120 session budgets"],"complete original file and semantic invariant declarations")
  for name in("qualify.py","gate.py","owner_decoder.py","input-contract.json"):need(read(q/name)==read(old/name),"whole unchanged original145 file "+name)
 return dict(gate=k,complete_files_verified=checked,no_qualification_executed=True)

def main(args):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure read-only publication")
 light_derivation_path=C/"package-rankn1347-original143-146-code-native-light-v1-derivation.json"
 ld=json.loads(read(light_derivation_path));need(ld["original_sha256"]=="aa86888428a12e57bd7e28a13b0ca4574bc55a25b58bae1570879d0701181f54","whole v3 publication origin")
 inverse(read(Path(ld["original_path"]),ld["original_sha256"]),read(Path(__file__),ld["derived_sha256"]),ld["edits"])
 pack_derivation_path=C/"package-rankn1347-original143-146-code-native-v3-derivation.json"
 pd=json.loads(read(pack_derivation_path));need(pd["original_sha256"]=="fc6a2ddea6884c18758e770867f7bd2c2b323b12e1b06b67477adb2483ac9bff","frozen v2 complete packager")
 inverse(read(Path(pd["original_path"]),pd["original_sha256"]),read(Path(ld["original_path"]),pd["derived_sha256"]),pd["edits"])
 intermediate_derivation_path=C/"package-rankn1347-original143-146-code-native-v2-derivation.json"
 ipd=json.loads(read(intermediate_derivation_path));need(ipd["original_sha256"]=="8b9448840a45dccdd2623ac250b0032583eb8a19c5fbf6db3a9292aff9df8681","frozen v1 complete packager")
 inverse(read(Path(ipd["original_path"]),ipd["original_sha256"]),read(Path(pd["original_path"]),pd["original_sha256"]),ipd["edits"])
 ancestor_derivation_path=C/"package-rankn1347-original143-146-code-native-v1-derivation.json"
 apd=json.loads(read(ancestor_derivation_path));need(apd["original_sha256"]=="1eede0548134a3ad962f974e8ad35a08b24643f550f8d5ffd96fc136047e1f03","complete original publication framework")
 inverse(read(Path(apd["original_path"]),apd["original_sha256"]),read(Path(ipd["original_path"]),ipd["original_sha256"]),apd["edits"])
 failure_path=B/"publication-rankn1347-original143-146-code-native-v1-failure/actual-authority-raw-v1.json"
 actual_record(failure_path,"9c9953a7ef6ab5998df1cba112d68605c3dc5305b9dab90174dda39e166548d8","1a268972121-10ced-c46e",None,None,exit_code=1)
 failure2_path=B/"publication-rankn1347-original143-146-code-native-v2-failure/actual-authority-raw-v1.json"
 actual_record(failure2_path,"c063332fc48d52e2befa30dd0c656d0dce55bb14cf28d4d047c8d79f7640b759","1a2689b3016-10ced-c4f9",None,None,exit_code=1)
 specraw=read(args.selection,args.expected_selection_sha256);spec=json.loads(specraw)
 inv=json.loads(read(Path(spec["inventory"]["path"]),spec["inventory"]["sha256"]))
 candidate=spec["candidate"];need(candidate["functions"]==1347 and candidate["source_sha256"]=="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"and candidate["native_sha256"]=="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260","own fixed candidate")
 need(sha(read(S/"aggregate.hepta"))==candidate["source_sha256"]and sha(read(S/"project.py"))==candidate["project_sha256"]and sha(read(S/"source-contract.json"))==candidate["contract_sha256"],"actual fixed source entity")
 checked=[];inverses=[];reports={}
 for k,g in spec["gates"].items():
  q=Path(g["qualification_directory"]);want=inv["production"][k]
  now=[str(p)for p in sorted(q.rglob("*"))if p.is_file()]
  need(now==[r["path"]for r in want],"entire frozen production census "+k)
  for row in want:
   raw=read(Path(row["path"]),row["sha256"]);need(len(raw)==row["bytes"]and WATCH[row["path"]]["mode"]==row["mode"],"complete source bytes/modes")
  contract=json.loads(read(Path(g["contract"]["path"]),g["contract"]["sha256"]))
  for name,pin in contract.get("local_inputs",{}).items():read(q/name,pin)
  inverses.append(whole_inverse_records(q,k));reports[k]={}
  for mode,job in g["jobs"].items():
   rr=g["reports"][mode];aa=g["authorities"][mode]
   r=json.loads(read(Path(rr["path"]),rr["sha256"]));reports[k][mode]=r
   need(r["source_sha256"]==candidate["source_sha256"],"actual result same complete candidate")
   if mode!="model":need(r["native_sha256"]==candidate["native_sha256"],"actual result same ELF")
   checked.append(dict(gate=k,mode=mode,**actual_record(Path(aa["path"]),aa["sha256"],job,Path(rr["path"]),rr["sha256"])))
  n=reports[k]["native"];p=reports[k]["pure"]
  if k=="143":
   need(n["cases"]==p["cases"]==1190 and n["frames"]==p["frames"]==26097 and n["counts"]==p["counts"]and n["counts"]["backward_calls"]==240 and n["counts"]["protocol_refusals"]==10,"all original clone counts and complete pure outcomes")
   need(p["native_report_sha256"]==g["reports"]["native"]["sha256"]and p["complete_original_gate_reexecuted"]is True and p["complete_request_response_Owner_sequence"]is True,"clone full original pure replay")
  elif k=="145":
   want=dict(cases=1428,success=749,rejected=679,backward=214,identity=490,copies=259,frames=36630,owner_reads=87725)
   need(n["counts"]==p["counts"]==want and n["children"]==p["children"]and n["complete_physical_files_sha256"]==p["complete_physical_files_sha256"],"all1428 native and pure dictionaries")
   m=reports[k]["model"];need(m["cases"]==1428 and m["failures"]==0 and m["counts"]=={x:want[x]for x in("success","rejected","backward","identity","copies")},"independent complete1428 model")
  else:
   need(n["reference_cases"]==p["reference_cases"]==spec["original_cases"][k]and n["execution"]==p["execution"]and n["complete_physical_files_sha256"]==p["complete_physical_files_sha256"],"full original query result dictionary and census")
   ex=n["execution"];need(ex["frames"]==spec["original_frames"][k]and ex["original_queries"]==(5460 if k=="144"else 18868)and ex["extra_queries"]==(20 if k=="144"else 7)and ex["packet_refusals"]==(32 if k=="144"else 34),"original query counts, controls and frames")
 PUB.mkdir(parents=True,exist_ok=False);PAY.mkdir();(PUB/"cas").mkdir()
 # Preserve every production source byte and mode. Ancestor HIA is an explicit prior publication.
 for k,rows in inv["production"].items():
  q=Path(spec["gates"][k]["qualification_directory"])
  for row in rows:select(Path(row["path"]),"production","tools/current_runtime/"+q.name+"/"+Path(row["path"]).relative_to(q).as_posix())
 for row in spec["programs"]:
  p=Path(row["path"]);read(p,row["sha256"]);select(p,"program",E+"/programs/"+p.name if row["bytes"]<=262144 else None)
 for p in(Path(__file__),light_derivation_path,Path(ld["original_path"]),pack_derivation_path,Path(pd["original_path"]),intermediate_derivation_path,Path(ipd["original_path"]),ancestor_derivation_path,Path(apd["original_path"]),failure_path,failure2_path,args.selection,Path(spec["inventory"]["path"])):
  select(p,"publication-program-or-selection",E+"/programs/"+p.name if p.stat().st_size<=262144 else None)
 # Every top-level original source/actual report, full census and source-input index is selected.
 large_excluded=[];evidence_roots=[]
 for k,g in spec["gates"].items():
  root=Path(g["output_directory"])
  for sub,rows in inv["evidence"][k].items():
   for row in rows:
    p=Path(row["path"]);read(p,row["sha256"])
    if p.name=="results.jsonl"and sub=="model-v1":large_excluded.append(row);continue
    if p.suffix in(".json",".jsonl",".py",".bin")or sub=="root":
     select(p,"actual-evidence",E+"/gate"+k+"/"+("root/"+p.name if sub=="root"else sub+"/"+p.name)if row["bytes"]<=262144 and p.suffix!=".bin"else None)
  for sub in("native-v1","pure-v1","model-v1"):
   d=root/sub
   if d.is_dir():evidence_roots.append((k,sub,d))
  for sub in sorted(root.iterdir()):
   if sub.is_dir()and ("source" in sub.name or "framework"in sub.name):
    for p in sorted(sub.rglob("*")):
     if p.is_file():select(p,"complete-source-preparation",E+"/gate"+k+"/"+p.relative_to(root).as_posix()if p.stat().st_size<=262144 else None)
  for sub in("native-v1","pure-v1"):
   w=root/sub/"worker-results"
   if w.is_dir():
    for p in sorted(w.glob("*.json")):select(p,"complete-worker-result")
  if k=="145":
   cases=sorted((root/"model-v1").glob("case-*"));need(len(cases)==1428,"all1428 actual model case directories")
   for d in cases:
    select(d/"report.json","complete-model-case-report");select(d/"expected.json","complete-fixed-case-expectation")
 for dname in spec["extra_source_directories"]:
  d=Path(dname)
  for p in sorted(d.rglob("*")):
   if p.is_file():select(p,"source-preparer-history",E+"/source-history/"+d.name+"/"+p.relative_to(d).as_posix()if p.stat().st_size<=262144 else None)
 # Preserve the actual reference observations and their entire small custody reports, without rerunning Torch.
 refdirs=set()
 for row in spec["fixed_reference_files"]:
  p=Path(row["path"]);raw=read(p,row["sha256"]);need(len(raw.splitlines())==row["cases"],"fixed full reference denominator")
  for line in raw.splitlines():json.loads(line)
  select(p,"complete-fixed-reference");refdirs.add(p.parent)
 for d in sorted(refdirs):
  for p in sorted(d.iterdir()):
   if p.is_file()and p.suffix==".json":select(p,"fixed-reference-custody",E+"/reference/"+d.parent.name+"/"+d.name+"/"+p.name if p.stat().st_size<=262144 else None)
 # Copy actual shared source/build proofs and receipts, not the aggregate or compiled binary.
 shared=[S/"source-contract.json"]
 source=B/"tensor-rankn-geometry-draft-v1/source-validation-v2"
 cold=B/"tensor-rankn-geometry-draft-v1/native-build-v2"
 shared += [source/"report.json",source/"actual-authority-raw-v1.json",cold/"report.json",cold/"actual-authority-raw-v1.json",cold/"cold/build.json",cold/"partition/manifest.json",cold/"input-inventory.json",cold/"complete-source-admission.json",cold/"complete-parent-admission.json"]
 for p in shared:
  select(p,"candidate-source-build-custody",E+"/candidate/"+p.relative_to(B/"tensor-rankn-geometry-draft-v1").as_posix())
 external(S/"aggregate.hepta","whole fixed candidate is published separately in "+candidate["source_build_publication_commit"])
 external(cold/"cold/heptatorch","actual own image is published separately; no two-cold claim in this qualification")
 # Reuse only the complete immutable indices emitted by the failed bounded V3 packager.
 previous_pub=B/"publication-rankn1347-original143-146-code-native-v3"
 package_failure=previous_pub/"actual-package-failure-raw-v1.json"
 actual_record(package_failure,"7bbd3b38e8db8b5459927a956475201a00655037699d95658351bd14aa6bd322","1a2689d002f-10ced-c528",None,None,exit_code=1)
 failed=json.loads(read(package_failure));out=json.loads(failed["output"]["content"][0]["text"])
 need(out["stderr"]["text"].splitlines()[-1]=="AssertionError: bounded selected source/reference/index archive","preserved packaging capacity refusal after complete indices")
 emitted=[json.loads(line)for line in out["stdout"]["text"].splitlines()]
 need(len(emitted)==10 and all(r["stage"]=="indexed-complete-record"for r in emitted),"all ten indices actually emitted")
 select(package_failure,"preserved-publication-failure",E+"/publication-history/v3-actual-package-failure.json")
 archived={};raw_counts={};full_indices=[]
 def archive_member(p,role):
  p=Path(p);raw=read(p);m=WATCH[str(p)]
  if str(p)not in archived:archived[str(p)]=dict(original_path=str(p),restored_path="originals/"+str(p).lstrip("/"),bytes=len(raw),sha256=m["sha256"],mode=m["mode"],role=role)
  if m["sha256"]not in CAS:
   cp=PUB/"cas"/m["sha256"];put(cp,raw,0o444);CAS[m["sha256"]]=dict(path=str(cp),bytes=len(raw))
 for k,g in spec["gates"].items():
  root=Path(g["output_directory"])
  for mode in g["jobs"]:
   p=previous_pub/"evidence-indices"/("gate"+k+"-"+mode+"-v1.json")
   raw=read(p);index=json.loads(raw);record_root=root/(mode+"-v1")
   need(index["schema"]=="heptatorch.rankn1347.complete-record-census.v1"and index["root"]==str(record_root),"actual full census root")
   rows=index["files"];need(len(rows)==len({r["path"]for r in rows}),"unique complete record index")
   for r in rows:
    need(r["path"]==str(record_root/r["relative_path"])and not PurePosixPath(r["relative_path"]).is_absolute()and ".."not in PurePosixPath(r["relative_path"]).parts,"exact indexed original paths")
    need(type(r["bytes"])is int and r["bytes"]>=0 and len(r["sha256"])==64 and type(r["mode"])is int,"full indexed byte and mode identity")
   record=[r for r in emitted if r["gate"]==k and r["mode"]==mode+"-v1"];need(len(record)==1 and record[0]["files"]==len(rows),"exact actual complete-index publication")
   for kind,rr in(("report",g["reports"][mode]),("authority",g["authorities"][mode])):
    match=[r for r in rows if r["path"]==rr["path"]];need(len(match)==1 and match[0]["bytes"]==rr["bytes"]and match[0]["sha256"]==rr["sha256"],"original actual report/authority present in full index")
   raw_counts[k+"/"+mode]=dict(files=len(rows),bytes=sum(r["bytes"]for r in rows))
   full_indices.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),records=len(rows),original_root=str(record_root)))
   archive_member(p,"complete-native-model-record-index")
 p=previous_pub/"all-external-raw-files.json";raw=read(p);old_external=json.loads(raw)
 need(old_external["full_native_model_raw_included"]is False and old_external["shared_source_publication"]==candidate["source_build_publication_commit"],"explicit full original raw boundary")
 archive_member(p,"complete-external-runtime-record-index")
 for row in spec["fixed_reference_files"]:archive_member(Path(row["path"]),"complete-fixed-reference-observations")
 direct_origins={r["origin"]for r in FILES.values()if r["origin"]is not None}
 omitted=[dict(r,included_in_selected_archive=False)for p,r in SELECTED.items()if p not in direct_origins and p not in archived]
 dep=dict(schema="heptatorch.rankn1347.explicit-external-source-custody.v1",files=omitted,shared_source_and_ELF=list(EXTERNAL.values()),full_native_model_raw_index_path=str(p),full_native_model_raw_index_sha256=sha(raw),qualification_contracts_unchanged=True,no_whole_offline_claim=True)
 dp=PUB/"external-source-custody.json";put(dp,enc(dep));archive_member(dp,"full-external-source-custody-index")
 members=sorted(archived.values(),key=lambda r:r["restored_path"])
 need(sum(r["bytes"]for r in CAS.values())<=256*1024*1024,"original selected archive cap preserved for explicit index/reference subset")
 mr=enc(dict(schema="heptatorch.rankn1347.selected-originals.v1",members=members,cas=[dict(sha256=h,bytes=r["bytes"])for h,r in sorted(CAS.items())]))
 put(PUB/"selected-members.json",mr)
 archive=PUB/"complete-indices-and-fixed-reference.cas.tar.xz"
 with tarfile.open(archive,"w:xz",format=tarfile.USTAR_FORMAT,preset=6)as tf:
  for name,raw in [("members.json",mr)]+[("cas/"+h,Path(r["path"]).read_bytes())for h,r in sorted(CAS.items())]:
   t=tarfile.TarInfo(name);t.size=len(raw);t.mode=0o444;t.uid=t.gid=t.mtime=0;tf.addfile(t,io.BytesIO(raw))
 raw=archive.read_bytes();parts=[]
 for n,start in enumerate(range(0,len(raw),9000000)):
  piece=raw[start:start+9000000];rel=E+"/archive/indices-reference.part"+str(n).zfill(4)
  payload(rel,piece,"binary-selected-archive");parts.append(dict(path=rel,bytes=len(piece),sha256=sha(piece),git_blob_sha1=git(piece),physical_path=str(PAY/rel),actual_github_object_created=False))
 archive_index=dict(schema="heptatorch.rankn1347.selected-cas-archive.v1",archive_bytes=len(raw),archive_sha256=sha(raw),members_sha256=sha(mr),selected_members=len(members),logical_selected_bytes=sum(r["bytes"]for r in members),unique_cas=len(CAS),unique_selected_bytes=sum(r["bytes"]for r in CAS.values()),parts=parts,full_native_model_raw_included=False,complete_shared_HIA_and_ELF_copied=False,scope="complete record indices plus all original fixed reference observations")
 payload(E+"/archive/index.json",enc(archive_index),"archive-index")
 payload(E+"/restore_selected.py",RESTORER.encode(),"restorer")
 r=subprocess.run([str(PURE),"-I","-S","-B",str(PAY/E/"restore_selected.py"),"--parts",str(PAY/E/"archive"),"--index",str(PAY/E/"archive/index.json"),"--output",str(PUB/"restored-selected")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,env={},check=False)
 put(PUB/"restore.stdout",r.stdout);put(PUB/"restore.stderr",r.stderr);need(r.returncode==0 and r.stderr==b"","actual full index/reference restore")
 for row in members:
  restored=PUB/"restored-selected"/row["restored_path"]
  need(restored.read_bytes()==read(Path(row["original_path"]),row["sha256"])and stat.S_IMODE(restored.stat().st_mode)==row["mode"],"all archived originals restored with exact bytes/modes")
 restore=json.loads(r.stdout);payload(E+"/selected-restore-report.json",enc(restore),"actual-restore-report")
 results=dict(candidate=candidate,actual_jobs=checked,complete_inverse_checks=inverses,reports=spec["gates"],record_censuses=raw_counts,complete_record_indices=full_indices,archive=archive_index,original_numbers={k:dict(cases=spec["original_cases"][k],native_frames=spec["original_frames"][k])for k in spec["gates"]},no_new_native_Torch_or_cold_execution=True,rankn147_cases_not_claimed=True,full_raw_not_in_git_packet=True,omitted_transitive_source_inputs=len(omitted),preserved_packager_failures=["c46e","c4f9","c528"])
 payload(E+"/RESULTS.json",enc(results),"actual-results-and-indices")
 readme="""# Original 143–146 regressions on the own rank-N 1347 image

All four domains passed new actual native execution and full pure replay on source b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94 and ELF 5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260. The exact source/build is separately published in commit 9ddfe90bb7424170e52332b86f19cbe480614782. The other external 1347 implementation is not used.

| Gate | Complete original domain | Native frames |
| --- | --- | ---: |
| 143 clone | 1,190 cases; 840 success; 350 refused; 240 backward; 10 protocol refusals | 26,097 |
| 144 is_contiguous | 2,730 cases; 5,460 queries; 20 extra queries; 32 bad packets | 44,183 |
| 145 contiguous | 1,428 cases; 749 success; 679 refused; 214 backward; 490 identity returns; 259 copies | 36,630 |
| 146 is_set_to | 4,717 cases; 18,868 queries; 7 extra queries; 34 bad packets | 115,406 |

The complete original 15-field comparisons, full Owner/response bytes, source/build custody checks and original budgets are unchanged. Each gate has its own actual original terminal/output, report and pure replay. Gate 145 also passed its independent full 1,428-case direct-entry HIA model; gate 146 passed the full 4,717-case predicate model and 10 semantic controls. These models do not represent OS transaction behavior. No previous numerical qualification or rank-N 147 result is transferred.

This increment includes every one of the 170 production files, execution/preparation/model programs, small actual reports and authorities. Its separately restorable metadata archive includes all original fixed reference observations and complete indices of every native, pure and model record. Every archived byte and POSIX mode was restored and compared with the physical original.

The large frame/Owner payloads, the candidate HIA/ELF and larger transitive source/custody documents remain explicit external dependencies with exact complete-file identities. This is not a wholly offline runtime replay bundle. The full earlier selected CAS remains on the evidence host; it is not represented as uploaded. Three publication-only failures are retained: raw-text authority schema, a descriptive invariant mistaken for a filename, and the fixed 256 MiB selected-archive cap. This new increment changes selection only; all actual gate results and predicates remain untouched. Immutable archive objects need actual upload receipts before Git publication. This program does not create a tree, commit or ref.
"""
 payload(E+"/README.md",readme.encode(),"documentation")
 rows=[FILES[k]for k in sorted(FILES)]
 need(sum(r["role"]=="production"for r in rows)==170,"all 170 complete production files")
 manifest=dict(schema="heptatorch.rankn1347.original143-146.code-native-publication.light.v1",files=rows,selected_members=len(members),unique_cas=len(CAS),all_selected_original_bytes_and_modes_verified=True,complete_native_and_pure_actual_pass=True,full_native_model_raw_included=False,source_and_image_separate_commit=candidate["source_build_publication_commit"],previous_complete_selection_retained=str(previous_pub))
 put(PUB/"manifest.json",enc(manifest));put(PUB/"binary-entries.json",enc(parts))
 tree=[dict(path=r["path"],mode=r["mode"],type="blob",**({"sha":r["git_blob_sha1"]}if r["role"]=="binary-selected-archive"else{"content":(PAY/r["path"]).read_text()}))for r in rows]
 tb=enc(tree);need(len(tb)<14*1024*1024,"bounded full text tree with explicit binary references");put(PUB/"tree-entries.json",tb)
 for r in rows:
  raw=(PAY/r["path"]).read_bytes();need(len(raw)==r["bytes"]and sha(raw)==r["sha256"]and git(raw)==r["git_blob_sha1"]and stat.S_IMODE((PAY/r["path"]).stat().st_mode)==r["original_mode"],"whole final payload hash and mode")
 report=dict(status="PASS_FOUR_GATES_COMPLETE_CODE_SMALL_RESULTS_FULL_INDICES_REFERENCE_AND_SELECTED_RESTORE_ONLY",files=len(rows),production_files=170,payload_bytes=sum(r["bytes"]for r in rows),tree_bytes=len(tb),tree_sha256=sha(tb),manifest_sha256=sha((PUB/"manifest.json").read_bytes()),selected_members=len(members),selected_logical_bytes=sum(r["bytes"]for r in members),unique_cas=len(CAS),archive=archive_index,complete_evidence_indices=full_indices,omitted_transitive_source_inputs=len(omitted),actual_jobs=checked,no_qualification_executed=True,immutable_archive_uploads_pending=True)
 put(PUB/"package-report.json",enc(report))
 origin=C/"prepare-publication-text-zlib-transport-v1.py";before=read(origin,"d218c6e20221366de8aee3b4ad734abe749dc0f36df771fcaacb2837bdb01bcf").decode()
 a='O=B/"publication-text-zlib-transport-v1"';b='O=B/"publication-rankn1347-original143-146-code-native-light-v1/transport"'
 lo=before.index("SPECS=[");hi=before.index("\ndef sha",lo);oldspec=before[lo:hi]
 pairs=[("tree",PUB/"tree-entries.json"),("manifest",PUB/"manifest.json"),("report",PUB/"package-report.json"),("binary",PUB/"binary-entries.json")]
 newspec="SPECS=[\n"+",\n".join("(%r,Path(%r),%d,%r)"%(name,str(p),p.stat().st_size,sha(p.read_bytes()))for name,p in pairs)+"]\n"
 after=before.replace(a,b,1).replace(oldspec,newspec,1);need(after.replace(newspec,oldspec,1).replace(b,a,1)==before,"whole original text transport inverse")
 put(PUB/"prepare-text-transport.py",after.encode());put(PUB/"transport-complete-derivation.json",enc(dict(original_path=str(origin),original_sha256=sha(before.encode()),derived_sha256=sha(after.encode()),edits=[dict(before=a,after=b,count=1),dict(before=oldspec,after=newspec,count=1)],whole_original_inverse=True)))
 r=subprocess.run([str(PURE),"-I","-S","-B",str(PUB/"prepare-text-transport.py")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,env={},check=False)
 put(PUB/"transport.stdout",r.stdout);put(PUB/"transport.stderr",r.stderr);need(r.returncode==0 and r.stderr==b"","original full metadata transport")
 for n,part in enumerate(parts):
  raw=Path(part["physical_path"]).read_bytes();d=PUB/"binary-transport"/("object-"+str(n).zfill(4));d.mkdir(parents=True)
  chunks=[]
  for z,off in enumerate(range(0,len(raw),45000)):
   chunk=raw[off:off+45000];text=base64.b64encode(chunk);p=d/("chunk-"+str(z).zfill(4)+".txt");put(p,text)
   chunks.append(dict(path=str(p),offset=off,raw_bytes=len(chunk),raw_sha256=sha(chunk),base64_bytes=len(text),base64_sha256=sha(text)))
  put(d/"index.json",enc(dict(schema="heptatorch.immutable-object-transport.v1",part=part,chunks=chunks,whole_bytes=len(raw),whole_sha256=sha(raw),git_blob_sha1=git(raw),actual_create_blob_performed=False)))
 print(json.dumps(dict(status=report["status"],files=len(rows),production_files=170,archive_members=len(members),archive_bytes=archive_index["archive_bytes"],archive_parts=len(parts),manifest_sha256=report["manifest_sha256"],tree_sha256=report["tree_sha256"],package_report_sha256=sha((PUB/"package-report.json").read_bytes()),transport_report_sha256=sha((PUB/"transport/report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--selection",type=Path,required=True);p.add_argument("--expected-selection-sha256",required=True);main(p.parse_args())

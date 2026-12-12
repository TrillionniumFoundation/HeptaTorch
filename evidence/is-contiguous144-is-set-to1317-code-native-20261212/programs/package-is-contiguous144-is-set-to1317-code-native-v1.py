#!/usr/bin/env python3
"""Read-only selection of frozen144 source/reference/results, portable CAS and full restore verification."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
D=B/"is-contiguous-native-draft-v1";S=B/"is-set-to1317-draft-v1/source-v1";N=B/"is-contiguous-memory-formats1317";QNEW=T/"tensor_is_contiguous_memory_format_qualification1317_v1"
PUB=B/"publication-is-contiguous144-is-set-to1317-code-native-v1";PAY=PUB/"payload"
E="evidence/is-contiguous144-is-set-to1317-code-native-20261212"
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
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated publication only")
 dr_path=C/"package-is-contiguous144-is-set-to1317-code-native-v1-derivation.json"
 own_deriv=json.loads(read(dr_path));own=read(Path(__file__),own_deriv["derived_sha256"])
 inverse(read(Path(own_deriv["original_path"]),own_deriv["original_sha256"]),own,own_deriv["edits"])
 PUB.mkdir(parents=True,exist_ok=False);PAY.mkdir();(PUB/"cas").mkdir()
 candidate="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79";native="f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"
 contract_raw=read(QNEW/"input-contract.json","179198dad5a0f936c365ab17b6cd7298af6e7376b4f7a74949ba32f2fab19427");contract=json.loads(contract_raw)
 need(contract["source_sha256"]==candidate and contract["native_sha256"]==native and contract["functions"]==1317 and contract["source_cases"]==2730 and contract["query_calls"]==5460 and contract["original_session_timeout_seconds"]==120 and contract["outer_actual_timeout_seconds"]==7200 and contract["model_qualification_transferred"]is False,"entire own bounded qualifier contract")
 code=read(QNEW/"qualify.py",contract["qualifier_sha256"]);framework=json.loads(read(QNEW/"framework-derivation.json",contract["framework_derivation_sha256"]))
 original=read(Path(framework["original_path"]),framework["original_sha256"]);inverse(original,code,framework["edits"])
 need(original==framework["complete_original_qualifier"].encode()and framework["reference_rows_changed"]is False and framework["comparison_predicates_changed"]is False and framework["original_case_queries_and_worker_loops_changed"]is False and framework["fixture_semantic_change"]is False,"whole original1313 qualifier and unchanged original case predicates")
 previous=json.loads(read(Path(framework["previous_framework_derivation_path"]),framework["previous_framework_derivation_sha256"]))
 inverse(read(Path(previous["original_path"]),previous["original_sha256"]),original,[dict(e,count=e.get("count",1))for e in previous["edits"]])
 preparer_deriv=json.loads(read(C/"prepare-is-contiguous1317-qualification-v1-derivation.json"))
 inverse(read(Path(preparer_deriv["original_path"]),preparer_deriv["original_sha256"]),read(C/"prepare-is-contiguous1317-qualification-v1.py",preparer_deriv["derived_sha256"]),preparer_deriv["edits"])
 # Complete primitive query, observer and worker bodies are copied byte for byte.
 import ast
 def functions(raw):
  text=raw.decode();return{n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 old,new=functions(original),functions(code)
 need(set(new)-set(old)=={"previous_admission"}and{n for n in old if old[n]!=new[n]}=={"binding","combined_proof","admission","main"},"exact source identity and report changes only")
 for name in("API","read","terminal","wrapped_authority","create_input","capture_tensor","run_case","run_controls","run_worker","initialize","final_counts"):
  need(old[name]==new[name],"entire original observer/fixture function "+name)
 actual=json.loads(read(N/"native-qualification-v1/report.json","d193b831207b300d3ac8b9e60376de7602c4cfe463ce40c3bf685d80a8741cf4"))
 pure=json.loads(read(N/"pure-readback-v1/report.json","c2c0bf0d64318a5bdc742fdfba84dc7dd786448d5afae6f8028f6e44d23604a1"))
 need(actual["status"]=="PASS_ALL_IS_CONTIGUOUS1317_NATIVE_QUERY_CASES_AND_CONTROLS"and pure["status"]=="PASS_COMPLETE_IS_CONTIGUOUS1317_PURE_READBACK","both actual completed modes")
 need(actual["source_sha256"]==pure["source_sha256"]==candidate and actual["native_sha256"]==pure["native_sha256"]==native and actual["contract_sha256"]==pure["contract_sha256"]==sha(contract_raw)and actual["functions"]==pure["functions"]==1317,"same own source/image/contract")
 need(actual["execution"]==pure["execution"]and actual["complete_physical_files_sha256"]==pure["complete_physical_files_sha256"],"complete original execution and physical census match")
 execution=actual["execution"]
 need(execution["cases"]==2730 and execution["original_queries"]==5460 and execution["extra_queries"]==20 and execution["packet_refusals"]==32 and execution["frames"]==44183 and execution["owner_reads"]==96577 and len(execution["children"])==8,"entire fixed domain and actual counters")
 for obj in(actual,pure):
  need(obj["reference_success_cases"]==2275 and obj["reference_refusal_cases"]==455 and obj["reference_cases"]==2730 and obj["all_original_inputs_expectations_and_predicates_unchanged"]is True and obj["all_inputs_unchanged"]is True and obj["parent_native_qualification_transferred"]is False and obj["Torch_executed"]is False,"all original fixed expectations and qualification boundary")
 need(actual["native_executed"]is True and pure["native_executed"]is False and pure["complete_response_and_full_Owner_bytes_replayed"]is True,"actual versus pure execution roles")
 need(read(N/"native-qualification-v1/admission.json")==read(N/"pure-readback-v1/admission.json"),"complete source admissions byte equal")
 jobs=[("qualification-source-v1","1a2680e5d2e-10ced-b675","0108a706dcc2d2ad7926fdcef3594eccda19f0943b9427e7f89ac8faec51b0d5"),("native-qualification-v1","1a2680fa318-10ced-b67e","48bf50b7b84a389d26d5125a22596cbe74b6d6c21e94d8ce3f31e43b6401aa02"),("pure-readback-v1","1a268135b62-10ced-b6a3","29900737f3a3346bb347ff0339a6cc02476300c0ec0ef8fd73c8b86c293095e7")]
 checked=[]
 for sub,job,pin in jobs:
  st,out=authority(N/sub/"actual-authority-raw-v1.json",pin,job);report=json.loads(read(N/sub/"report.json"))
  need(json.loads(out["stdout"]["text"].splitlines()[-1])==report,"entire actual report equals original final stdout")
  checked.append(dict(directory=sub,job_id=job,state=st["state"],exit_code=st["exit_code"],stdout_bytes=out["stdout"]["size"],stderr_bytes=out["stderr"]["size"],authority_sha256=pin))
 controls=json.loads(read(N/"qualification-source-v1/source-controls.json","949c695ebd7d9da95e3c34a1f37ba5ea6f7ddf200bdf41ed43485bad7b790675"))
 need(controls["refusals"]==56 and controls["inherited_refusals"]==42 and controls["new_previous_refusals"]==14 and len(controls["fixture_sequences"])==2,"all original42 and new14 source refusal controls")
 small_tree(QNEW,"tools/current_runtime/tensor_is_contiguous_memory_format_qualification1317_v1")
 for path,pin in contract["pinned_inputs"].items():
  p=Path(path);raw=read(p,pin)
  if p.name=="aggregate.hepta":external(p,"complete previously frozen HIA aggregate outside this query qualification increment")
  else:select(p,"complete-pinned-qualification-source-input")
 scripts=[C/"prepare-is-contiguous1317-qualification-v1.py",C/"prepare-is-contiguous1317-qualification-v1-derivation.json",C/"is-contiguous1317-qualified-source-v1-payload.json",Path(__file__),dr_path]
 for p in scripts:select(p,"program",E+"/programs/"+p.name)
 for stem in("is-contiguous1317-qualification-source-v1","is-contiguous1317-full2730-native-v1","is-contiguous1317-full2730-pure-v1"):
  for suffix in("intent.json","actual-launch.json"):
   p=C/(stem+"-"+suffix);select(p,"actual-launch",E+"/launches/"+p.name)
 for sub in("qualification-source-v1","native-qualification-v1","pure-readback-v1"):
  root=N/sub
  for p in sorted(root.iterdir()):
   if p.is_file()and p.suffix in(".py",".json"):select(p,"actual-source-or-execution-evidence",E+"/"+sub+"/"+p.name if p.stat().st_size<=262144 else None)
  if sub=="qualification-source-v1":
   for p in sorted((root/"source-admission").rglob("*")):
    if p.is_file():select(p,"actual-source-admission",E+"/"+sub+"/source-admission/"+p.name if p.stat().st_size<=262144 else None)
 reference=read(D/"reference-v1/observations.jsonl","e791efc0511f993acf7a826f3be6e98d535911f4beae23fa829bf36be9aef703")
 rows=[json.loads(x)for x in reference.splitlines()]
 need(len(rows)==2730 and [r["spec"]["index"]for r in rows]==list(range(2730))and sum(len(r["observations"])for r in rows)==5460,"complete unchanged fixed reference denominator")
 select(D/"reference-v1/observations.jsonl","original-fixed-reference")
 for name in("report.json","authoritative-terminal.json","authoritative-output.json"):
  select(D/"reference-v1"/name,"original-fixed-reference-custody",E+"/reference/"+name)
 ref_terminal=json.loads(read(D/"reference-v1/authoritative-terminal.json","a8e56155a027d6c9de73c3f013230ef730c72d9ffce09d4953ad222ff15053bf"))
 ref_output=json.loads(read(D/"reference-v1/authoritative-output.json","7770478a0a9832b1b6c39c316d4f7c9791c36c23dba5b3b87f9283e729bca074"))
 need(ref_terminal["job_id"]==ref_output["job_id"]=="1a26774078b-10ced-b0aa"and ref_terminal["state"]=="succeeded"and ref_terminal["exit_code"]==0 and ref_output["stdout"]["eof"]is True and ref_output["stderr"]["eof"]is True,"original successful fixed reference identity")
 for child in execution["children"]:
  name=child["label"]+".json";a=N/"native-qualification-v1/worker-results"/name;b=N/"pure-readback-v1/worker-results"/name
  raw=select(a,"whole-native-worker-result");need(sha(raw)==child["result_sha256"]and raw==select(b,"whole-pure-worker-result"),"every complete native/pure worker result byte equal")
 root=N/"native-qualification-v1";census=json.loads(read(root/"complete-physical-files.json",actual["complete_physical_files_sha256"]))
 need({p.relative_to(root).as_posix()for p in(root/"children").rglob("*")if p.is_file()}=={r["path"]for r in census},"complete physical original child census")
 for row in census:
  rel=PurePosixPath(row["path"]);need(not rel.is_absolute()and".."not in rel.parts,"safe complete original path")
  p=root/row["path"];raw=read(p,row["sha256"]);need(len(raw)==row["bytes"]and WATCH[str(p)]["mode"]==row["mode"],"all native physical bytes/modes unchanged")
  if p.suffix==".json":select(p,"whole-native-metadata")
  else:external(p,"full native frame/Owner raw retained externally",row)
 for sub in("native-qualification-v1","pure-readback-v1"):
  inventory=json.loads(read(N/sub/"input-inventory.json"))
  for path,row in inventory.items():
   p=Path(path);raw=read(p,row["sha256"]);need(len(raw)==row["bytes"]and WATCH[str(p)]["mode"]==row["mode"],"all original runtime input inventory bytes and modes")
   if str(p)not in SELECTED:external(p,"original qualification input outside selected archive",row)
 cold=B/"is-set-to1317-draft-v1/native-build-v1"
 for p in(S/"source-contract.json",S/"report.json",S/"actual-authority-raw-v1.json"):select(p,"actual1317-source-custody",E+"/candidate-source/"+p.name)
 for p in(cold/"report.json",cold/"actual-authority-raw-v1.json",cold/"cold/build.json",cold/"partition/manifest.json"):select(p,"actual1317-build-custody",E+"/candidate-build/"+("partition-manifest.json"if p.name=="manifest.json"else p.name))
 external(S/"aggregate.hepta","entire1317 production HIA separately published")
 external(cold/"cold/heptatorch","actual1317 image separately published")
 # All selected original modes and full bytes have a content-addressed portable archive.
 members=sorted(SELECTED.values(),key=lambda r:r["restored_path"]);need(sum(r["bytes"]for r in CAS.values())<=256*1024*1024,"bounded metadata/source archive")
 member_bytes=enc(dict(schema="heptatorch.is-contiguous144.selected-originals.v1",members=members,cas=[dict(sha256=h,bytes=r["bytes"])for h,r in sorted(CAS.items())]))
 put(PUB/"selected-members.json",member_bytes)
 archive=PUB/"selected-code-reference-reports.cas.tar.xz"
 with tarfile.open(archive,"w:xz",format=tarfile.USTAR_FORMAT,preset=6)as tf:
  for name,raw in[("members.json",member_bytes)]+[("cas/"+h,Path(row["path"]).read_bytes())for h,row in sorted(CAS.items())]:
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o444;info.uid=info.gid=0;info.mtime=0;tf.addfile(info,io.BytesIO(raw))
 rawarchive=archive.read_bytes();encoded=base64.b64encode(rawarchive)
 payload(E+"/archive/selected-code-reference-reports.cas.tar.xz.base64",encoded,"portable-selected-evidence")
 archive_index=dict(schema="heptatorch.is-contiguous144.selected-cas-archive.v1",encoding="base64",archive_bytes=len(rawarchive),archive_sha256=sha(rawarchive),encoded_bytes=len(encoded),encoded_sha256=sha(encoded),members_sha256=sha(member_bytes),selected_members=len(members),unique_cas=len(CAS),logical_selected_bytes=sum(r["bytes"]for r in members),unique_bytes=sum(r["bytes"]for r in CAS.values()),large_native_raw_not_included=True,no_new_model_executed=True,candidate1317_aggregate_not_copied=True)
 payload(E+"/archive/index.json",enc(archive_index),"archive-index")
 restorer="#!/usr/bin/env python3\n\"\"\"Restore only this package's complete selected source/reference/report originals.\"\"\"\nfrom pathlib import Path,PurePosixPath\nimport argparse,base64,hashlib,io,json,os,tarfile\ndef sha(b):return hashlib.sha256(b).hexdigest()\ndef need(x,m):\n if not x:raise AssertionError(m)\ndef main(a):\n index=json.loads(a.index.read_bytes());encoded=a.archive.read_bytes()\n need(len(encoded)==index[\"encoded_bytes\"]and sha(encoded)==index[\"encoded_sha256\"],\"whole encoded archive\")\n raw=base64.b64decode(encoded,validate=True);need(len(raw)==index[\"archive_bytes\"]and sha(raw)==index[\"archive_sha256\"],\"whole archive\")\n a.output.mkdir(parents=True,exist_ok=False)\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tf:\n  rows=tf.getmembers();names=[r.name for r in rows];need(len(names)==len(set(names))and all(r.isfile()and not PurePosixPath(r.name).is_absolute()and \"..\"not in PurePosixPath(r.name).parts for r in rows),\"exact safe regular archive members\")\n  mr=tf.extractfile(\"members.json\").read();need(sha(mr)==index[\"members_sha256\"],\"complete members\")\n  members=json.loads(mr);wanted={\"members.json\"}|{\"cas/\"+r[\"sha256\"]for r in members[\"cas\"]};need(set(names)==wanted,\"complete archive census\")\n  cas={}\n  for r in members[\"cas\"]:\n   b=tf.extractfile(\"cas/\"+r[\"sha256\"]).read();need(len(b)==r[\"bytes\"]and sha(b)==r[\"sha256\"],\"complete CAS bytes\");cas[r[\"sha256\"]]=b\n  for r in members[\"members\"]:\n   rel=PurePosixPath(r[\"restored_path\"]);need(not rel.is_absolute()and \"..\"not in rel.parts,\"safe restored path\")\n   p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True)\n   with p.open(\"xb\")as f:f.write(cas[r[\"sha256\"]])\n   os.chmod(p,r[\"mode\"]);need(p.stat().st_size==r[\"bytes\"]and sha(p.read_bytes())==r[\"sha256\"]and p.stat().st_mode&0o7777==r[\"mode\"],\"restored full bytes/mode\")\n print(json.dumps(dict(status=\"PASS_ALL_SELECTED_ORIGINALS_RESTORED\",members=len(members[\"members\"]),logical_bytes=sum(r[\"bytes\"]for r in members[\"members\"]),large_native_raw_included=False)),flush=True)\nif __name__==\"__main__\":\n p=argparse.ArgumentParser();p.add_argument(\"--archive\",type=Path,required=True);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True);main(p.parse_args())\n";
 payload(E+"/restore_selected.py",restorer.encode(),"restorer")
 result=subprocess.run([str(PURE),"-I","-S","-B",str(PAY/E/"restore_selected.py"),"--archive",str(PAY/E/"archive/selected-code-reference-reports.cas.tar.xz.base64"),"--index",str(PAY/E/"archive/index.json"),"--output",str(PUB/"restored-selected")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False,env={})
 put(PUB/"restore.stdout",result.stdout);put(PUB/"restore.stderr",result.stderr);need(result.returncode==0 and result.stderr==b"","actual complete selected restore")
 for row in members:
  restored=PUB/"restored-selected"/row["restored_path"];need(restored.read_bytes()==read(Path(row["original_path"]),row["sha256"])and stat.S_IMODE(restored.stat().st_mode)==row["mode"],"every restored member matches live frozen original full bytes/mode")
 restore_report=json.loads(result.stdout);payload(E+"/selected-restore-report.json",enc(restore_report),"actual-restore-report")
 # The full external byte index is retained in the selected package without duplicating raw evidence.
 ext=enc(dict(schema="heptatorch.is-contiguous144.external-custody.v1",files=sorted(EXTERNAL.values(),key=lambda x:x["path"]),complete_native_file_census_sha256=actual["complete_physical_files_sha256"],candidate_source_sha256=actual["source_sha256"],not_a_full_offline_native_record_bundle=True))
 payload(E+"/external-custody.json.zlib.base64",base64.b64encode(zlib.compress(ext,9)),"external-custody-index")
 payload(E+"/external-custody-index.json",enc(dict(codec="zlib+base64",raw_bytes=len(ext),raw_sha256=sha(ext),records=len(EXTERNAL),file="external-custody.json.zlib.base64")),"external-index")
 readme="""# is_contiguous on the independent 1,317-function candidate

This increment qualifies the unchanged opcode 144 query on source f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79 and its actual image f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71. It does not transfer the earlier 1313 native result or claim the entire runtime has been qualified.

## Actual scope

The complete original 2,730 fixed cases and 5,460 queries passed in native b67e and independent pure b6a3. The original 2,275 successful cases and 455 expected refusals are unchanged. The original controls add 20 queries and 32 invalid packets. All 44,183 frames, 96,577 full Owner observations, eight complete worker reports and the complete physical-file census were replayed exactly.

All fifteen independently frozen public Tensor fields remain checked before and after queries. The complete original actual as_strided, real public detach 19 and release sequence remains byte-identical. Successful queries preserve full Owner contents, length and live count under the original transport-pointer rule; failure packets preserve the entire Owner dictionary including pointer. Original retained gradients, stale-view no-refresh checks, FE packet rollback and all 5,056 generator bytes remain checked.

The original fixed Python 3.12 invocation, 7200-second process budget and 120-second session budget are unchanged. This increment did not run a new Torch reference or another cold build. The own 1317 source and actual single cold evidence remain explicit inputs; no second-cold or unrestricted upstream API claim is made.

## Complete source provenance

The entire new qualifier is an 18-edit explicit inverse to the original 1313 qualifier, whose complete original 1304 inverse is also rechecked. Only binding, combined_proof, admission and report identities change, plus one previous_admission helper. API, capture_tensor, create_input, run_case, run_controls, run_worker and all ownership and numerical comparisons remain byte-identical.

The source preparation preserves all 42 original refusal controls and adds 14 explicit immediate-parent identity refusals. The original two inert fixture-sequence checks remain unchanged. Native and pure independently performed full own source/build/reference admission, and the complete admission files are byte-identical.

## Included versus external originals

The three new qualification production files, complete original/derived programs and inverses, original fixed reference, all actual source/native/pure reports and raw H authorities, all complete native/pure worker results and selected metadata are in the portable CAS archive. The restorer was actually run and every selected original byte and physical mode was compared against its frozen source.

The complete 1317 HIA aggregate, cold image and large native frame/Owner files are external dependencies, individually recorded with path, size, hash and mode. Their complete file census is preserved and was checked against the live frozen records during packaging. This packet is a source/result increment, not a fully offline native-record bundle. Earlier1313 evidence and historical fixture failures remain unchanged in their existing publications.
"""
 payload(E+"/README.md",readme.encode(),"documentation")
 payload(E+"/RESULTS.json",enc(dict(source_sha256=actual["source_sha256"],native_sha256=actual["native_sha256"],execution=execution,reference_success_cases=2275,reference_refusal_cases=455,reference_cases=2730,source_refusals=dict(inherited=42,new_previous=14,total=56),actual_jobs=checked,large_raw_external_files=len(EXTERNAL),selected_archive=archive_index,no_new_Torch_reference_or_cold=True)),"results")
 # Final payload is entirely text; encoded CAS needs no separate unuploaded Git object.
 rows=[FILES[k]for k in sorted(FILES)];need(all((PAY/r["path"]).read_bytes().decode("utf-8")is not None for r in rows),"every full text payload")
 manifest=dict(schema="heptatorch.is-contiguous144.code-native-publication.v1",files=rows,selected_members=len(members),unique_cas=len(CAS),all_selected_original_bytes_and_modes_verified=True,full_native_raw_included=False,source_aggregate1317_included=False,candidate_source_sha256=actual["source_sha256"],native_cases=2730,original_queries=5460,extra_queries=20,packet_refusals=32,complete_native_and_pure_actual_pass=True)
 put(PUB/"manifest.json",enc(manifest))
 tree=[dict(path=r["path"],mode=r["mode"],type="blob",content=(PAY/r["path"]).read_text())for r in rows]
 treebytes=enc(tree);need(len(treebytes)<14*1024*1024,"bounded whole text tree under16MiB root decoder");put(PUB/"tree-entries.json",treebytes)
 for row in rows:
  raw=(PAY/row["path"]).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]and stat.S_IMODE((PAY/row["path"]).stat().st_mode)==row["original_mode"],"complete final payload readback")
 report=dict(status="PASS_IS_CONTIGUOUS144_IS_SET_TO1317_SELECTED_CODE_REFERENCE_ACTUAL_REPORTS_AND_RESTORE_ONLY",files=len(rows),production_files=sum(r["role"]=="production"for r in rows),payload_bytes=sum(r["bytes"]for r in rows),tree_bytes=len(treebytes),tree_sha256=sha(treebytes),manifest_sha256=sha((PUB/"manifest.json").read_bytes()),selected_members=len(members),selected_logical_bytes=sum(r["bytes"]for r in members),unique_cas=len(CAS),archive=archive_index,external_files=len(EXTERNAL),native_or_Torch_executed=False,original_actual_jobs=checked)
 put(PUB/"package-report.json",enc(report))
 # Exact original compression transport with only output root/spec list changed.
 origin=C/"prepare-publication-text-zlib-transport-v1.py";old=read(origin,"d218c6e20221366de8aee3b4ad734abe749dc0f36df771fcaacb2837bdb01bcf").decode()
 oa='O=B/"publication-text-zlib-transport-v1"';na='O=B/"publication-is-contiguous144-is-set-to1317-code-native-v1/transport"'
 lo=old.index("SPECS=[");hi=old.index("\ndef sha",lo);before_specs=old[lo:hi]
 specs=[("tree",PUB/"tree-entries.json"),("manifest",PUB/"manifest.json"),("report",PUB/"package-report.json")]
 after_specs="SPECS=[\n"+",\n".join("(%r,Path(%r),%d,%r)"%(name,str(p),p.stat().st_size,sha(p.read_bytes()))for name,p in specs)+"]\n"
 derived=old.replace(oa,na,1).replace(before_specs,after_specs,1);need(derived.replace(after_specs,before_specs,1).replace(na,oa,1)==old,"entire original transport source inverse")
 tp=PUB/"prepare-text-transport.py";put(tp,derived.encode());put(PUB/"transport-complete-derivation.json",enc(dict(original_path=str(origin),original_sha256=sha(old.encode()),derived_sha256=sha(derived.encode()),edits=[dict(before=oa,after=na,count=1),dict(before=before_specs,after=after_specs,count=1)],whole_original_inverse=True)))
 tr=subprocess.run([str(PURE),"-I","-S","-B",str(tp)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,env={},check=False)
 put(PUB/"transport.stdout",tr.stdout);put(PUB/"transport.stderr",tr.stderr);need(tr.returncode==0 and tr.stderr==b"","complete original text transport")
 print(json.dumps(dict(status=report["status"],files=len(rows),production_files=report["production_files"],selected_members=len(members),payload_bytes=report["payload_bytes"],manifest_sha256=report["manifest_sha256"],tree_sha256=report["tree_sha256"],package_report_sha256=sha((PUB/"package-report.json").read_bytes()),transport_report_sha256=sha((PUB/"transport/report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();main(p.parse_args())

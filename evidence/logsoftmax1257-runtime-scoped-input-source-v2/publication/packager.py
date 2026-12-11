#!/usr/bin/env python3
"""Package completed scoped-input source evidence, without running source qualification, Torch, native or compiler."""
import argparse,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
Q=T/"logsoftmax_private_nan1257_runtime_qualification_v2"
OLD=T/"logsoftmax_private_nan1257_runtime_qualification_v1"
S=B/"logsoftmax1257-runtime-scoped-input-source-v2"
BASELINE=B/"logsoftmax-private-nan1257-runtime-source-v1"
P=B/"publication-logsoftmax1257-runtime-scoped-input-source-v2"
E="evidence/logsoftmax1257-runtime-scoped-input-source-v2"
SCHEMA="heptatorch.logsoftmax1257.scoped-input-source-evidence.v2"
RESTORE=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-logsoftmax1257-runtime-scoped-input-source-v2.py");RPIN="dfe95418c3df3f999831bd1d51be8a2def0183fb335dc6ce354847c814fc0add"
DERIV=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-logsoftmax1257-runtime-scoped-input-source-v2-derivation.json");DPIN="917c78398ee48b4395ac066482c88e436105b015cf98d293199dbbc3a2dcc0a5"
PARENT=C/"restore-logsoftmax1257-runtime-source-and-binding-v1.py";PPIN="7ee410e945a3ab548913581419ddf2c7e0046194d6a018330c6bb4a3bd2e1174"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
CONTRACT="488f7032f8370208b2cb1a9a5f93b2bc3ff39962d62849a24583df5235a938c1"
REPORT="04f86717b51f4ef2423763e63b4f1991eceadfb9d3d7640e2865ddeb642f8917"
AUTHORITY="c94513ed0e872d04db83e21e72effb3ea384777f4c3771d40a51322768a96355"
CONTROLLER=C/"run-logsoftmax1257-original462-scoped-input-native-v2.py"
CONTROLLER_SHA="9ed623a542589524290e6c6319c3d13ea0bedb7d133eed8ca7c1e53c582091a7"
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical single-link original")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_nlink,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable complete original "+str(path));return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def dump(path,x):write(path,enc(x))
def census(root):
 out=[]
 for path in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
  st=path.lstat()
  if stat.S_ISDIR(st.st_mode):continue
  need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"entire directory has only regular single-link originals")
  out.append(path.relative_to(root).as_posix())
 return out
def unwrap(v):
 need(v.get("isError",False)is False and len(v["content"])==1 and v["content"][0]["type"]=="text","complete original H result")
 return json.loads(v["content"][0]["text"])
def terminal(s,o,job):
 need(s["job_id"]==o["job_id"]==job and s["state"]=="succeeded"and type(s["exit_code"])is int and s["exit_code"]==0,"genuine original successful identity")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(s[k]is True,"confirmed complete output")
 for k in("cancelled","timed_out","automatic_retry"):need(s[k]is False,"no retry timeout or cancellation")
 for ch in("stdout","stderr"):
  v=o[ch];raw=bytes.fromhex(v["bytes_hex"])
  need(raw==v["text"].encode()and v["offset"]==0 and v["next_offset"]==v["size"]==len(raw)and v["eof"]is True,"all original output bytes")
  need(s["log_bytes"][ch]==dict(seen=len(raw),stored=len(raw))and s["log_synced"][ch]is True and s["log_errors"][ch]is None and s["log_truncated"][ch]is False,"complete H byte accounting")
 need(o["stderr"]["size"]==0,"successful original has no stderr")

def main(args):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"pure packaging only")
 selfraw=read(Path(__file__).resolve(),args.expected_self_sha256)
 raw_controller=read(CONTROLLER,CONTROLLER_SHA)
 cmod=types.ModuleType("completed_scoped_input_source_admission_read_only");cmod.__file__=str(CONTROLLER)
 exec(compile(raw_controller,str(CONTROLLER),"exec",dont_inherit=True,optimize=0),cmod.__dict__)
 report_raw=read(S/"report.json",REPORT);authority_raw=read(S/"actual-terminal-and-output.json",AUTHORITY)
 report=cmod.source_admission(report_raw,authority_raw)
 need(report["all_original_numeric_reference_and_physical_predicates_unchanged"]is True and report["entire_original_runner_inverse"]is True,"whole unchanged old gate")
 contract=json.loads(read(Q/"source-contract.json",CONTRACT))
 need(census(Q)==sorted(list(contract["local_inputs"])+["source-contract.json"])and len(census(Q))==15,"complete fifteen-file production")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 old_contract=json.loads(read(OLD/"source-contract.json",contract["original_runtime_contract_sha256"]))
 need(census(OLD)==sorted(list(old_contract["local_inputs"])+["source-contract.json"])and len(census(OLD))==7,"complete unchanged original seven")
 for name,pin in old_contract["local_inputs"].items():read(OLD/name,pin)
 for name,pin in old_contract["original_test_inputs"].items():read(R/name,pin)
 def inverse(now,origin,metadata,left,right):
  raw=now;d=json.loads(metadata)
  for e in reversed(d["edits"]):
   after=e[right].encode();before=e[left].encode()
   need(raw.count(after)==e["count"],"whole exact inverse anchor");raw=raw.replace(after,before)
  need(raw==origin and sha(now)==d["derived_sha256"]and sha(origin)==d["original_sha256"],"complete whole-file inverse")
 inverse(read(Q/"run.py"),read(Q/"origin/run.py"),read(Q/"run-derivation.json"),"old","new")
 inverse(read(Q/"input_transaction.py"),read(Q/"origin/input_transaction.py"),read(Q/"input-transaction-derivation.json"),"before","after")
 inverse(read(Q/"transaction_controls.py"),read(Q/"origin/transaction_controls.py"),read(Q/"transaction-controls-derivation.json"),"old","new")
 inverse(read(RESTORE,RPIN),read(PARENT,PPIN),read(DERIV,DPIN),"before","after")
 need(read(Q/"origin/run.py")==read(OLD/"run.py")and read(Q/"origin/source_profile.py")==read(OLD/"source_profile.py"),"original physical old source preserved")
 baseline_im=json.loads(read(BASELINE/"input-manifest.json",contract["baseline_source_inputs"]["input-manifest.json"]))
 need(len(baseline_im)==1758,"all original physical source identities")
 first_im=None;input_identities=None
 for item in report["profiles"]:
  o=S/("profile-"+str(item["index"]))
  proof=read(o/"source-proof.json",item["source_proof_sha256"]);canonical=read(o/"canonical800.hepta",item["canonical800_sha256"])
  need(proof==read(BASELINE/"source-proof.json",contract["baseline_source_inputs"]["source-proof.json"])and canonical==read(BASELINE/"canonical800.hepta",contract["canonical800_sha256"]),"every independently executed proof equals complete old bytes")
  im=read(o/"input-manifest.json",item["input_manifest_sha256"]);values=json.loads(im)
  need(len(values)==item["input_files"]==1795 and all(values.get(k)==v for k,v in baseline_im.items()),"each full recorded map includes every original exact1758 identity")
  if first_im is None:first_im=im;input_identities=values
  else:need(im==first_im,"two independent complete input maps equal")
  trans=json.loads(read(o/"input-transaction.json",item["input_transaction_sha256"]))
  need(trans["closed"]is True and trans["input_nodes_executed"]==48 and trans["input_map_full_byte_reread_reuses"]==70
   and trans["source_verifications_actually_executed"]==56 and trans["source_proof_cache_used"]is False
   and trans["cross_profile_cache_used"]is False and trans["original_module_or_function_modified"]is False
   and all(r["complete_inverse"]is True for r in trans["complete_derivations"]),"actual complete source functions and explicit whole-module inverse")
  read(o/"input-sharing.json",item["input_sharing_sha256"])
 guard=B/"logsoftmax1257-runtime-native-controller-controls-v2"
 gr=json.loads(read(guard/"report.json","851ce9647b2def2cc1a3e7c7482a99867c209bd56b92a933b37988b6bb3739a7"))
 need(gr["actual_refusals"]==37 and gr["actual_original_source_admission_positive"]is True and gr["native_executed"]is False,"actual controller control gate only")
 ga=json.loads(read(guard/"actual-terminal-and-output.json","29fff6e90b2e6fc13a253c1ab32c308889a95356774dca4d2a9bd92201c268f7"))
 terminal(unwrap(ga["terminal"]),unwrap(ga["output"]),"1a266def9db-10ced-aa75")
 P.mkdir();contents={};originals=[];directories={};excluded=[];payload={}
 def add(path,name,role,pin=None):
  raw=read(path,pin);need(name not in contents and not name.startswith("/")and ".."not in Path(name).parts,"unique archive path")
  contents[name]=raw;originals.append(dict(path=name,source_path=str(path),role=role,bytes=len(raw),mode=stat.S_IMODE(path.lstat().st_mode),sha256=sha(raw),git_blob_sha1=git(raw)))
 def snapshot(path):
  s=path.lstat();r=dict(path=str(path),mode=stat.S_IMODE(s.st_mode),link_count=s.st_nlink)
  if stat.S_ISDIR(s.st_mode):r["kind"]="directory"
  elif stat.S_ISLNK(s.st_mode):r.update(kind="symlink",link_text=os.readlink(path))
  else:
   need(stat.S_ISREG(s.st_mode),"only documented regular/link fixtures")
   raw=path.read_bytes();z=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
   need(key(s)==key(z)and len(raw)==s.st_size,"stable full fixture witness without admitting it")
   r.update(kind="regular",bytes=len(raw),sha256=sha(raw))
  return r
 def directory(root,prefix,role,selector=None):
  selected=[];omitted=[]
  for path in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
   rel=path.relative_to(root).as_posix()
   if selector is not None and not selector(rel):
    omitted.append(snapshot(path));continue
   s=path.lstat()
   if stat.S_ISDIR(s.st_mode):continue
   need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"selected complete files remain regular single-link")
   add(path,prefix+"/"+rel,role);selected.append(rel)
  directories[role]=dict(path=str(root),selected_files=selected,excluded_fixture_witnesses=omitted,
   full_directory_bytes_archived=not omitted)
  excluded.extend(omitted)
 def pub(name,raw,origin=None):
  need(name not in payload and not name.startswith("/")and ".."not in Path(name).parts,"unique publication path")
  path=P/"payload"/name;write(path,raw)
  payload[name]=dict(path=name,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(path),original_source=origin)
 directory(Q,"production","new_production")
 directory(OLD,"original-production","old_production")
 directory(B/"logsoftmax1257-runtime-scoped-input-install-v2","installation","actual_installation")
 # Mutation fixture bytes are deliberately outside this completed-source document packet.
 # They remain in place. Their complete path/type/mode/link-text/content-hash inventory is included.
 directory(S,"source-completion","actual_two_profiles",lambda x:x=="transaction-controls"or x=="transaction-controls/report.json"or not x.startswith("transaction-controls/"))
 directory(guard,"controller-controls","actual_controller_controls")
 directory(B/"logsoftmax1257-runtime-input-sharing-complete-comparison-v1","original-complete-equality","actual_original_complete_equality")
 directory(B/"logsoftmax1257-runtime-input-sharing-controls-v1","initial-controls","initial_actual_controls",lambda x:"/"not in x and x.endswith(".json"))
 directory(B/"logsoftmax1257-runtime-source-cost-diagnostic-v1","original-cost","bounded_cost_diagnostic")
 directory(B/"logsoftmax1257-runtime-input-call-closure-v1","call-closure","complete_call_closure")
 directory(B/"logsoftmax1257-runtime-input-metadata-closure-v1","metadata-closure","complete_metadata_closure")
 directory(B/"logsoftmax1257-runtime-input-sharing-draft-v1","sharing-original-framework","sharing_draft")
 for name,pin in old_contract["original_test_inputs"].items():add(R/name,"original-numerical-gate/"+Path(name).name,"whole_frozen_numerical_gate",pin)
 for name,pin in contract["baseline_source_inputs"].items():add(BASELINE/name,"old-source-completion/"+name,"old_full_source_proof",pin)
 for name in("authoritative-terminal.json","authoritative-output.json","actual-terminal-and-output.json"):
  add(BASELINE/name,"old-source-completion/"+name,"old_actual_H")
 extras=[
 (C/"prepare-logsoftmax1257-runtime-scoped-input-v2.py","framework/prepare.py","1879c869e44c9bc5cbf1b4fdf31ff2789631bc324489fd5304ec3eeaf6029d8d"),
 (C/"logsoftmax1257-runtime-scoped-input-payload-v2.json","framework/payload.json","26585272026dc61d94cce40b3b0696d125e5d3f9cf184fc38d978c856425d433"),
 (C/"compare-logsoftmax1257-runtime-input-sharing-complete-v1.py","framework/original-complete-comparison.py","441257f09d822a49cc299d2ff57d3026e3ccf65b01becb7ff931a659a8b86374"),
 (C/"check-logsoftmax1257-runtime-input-sharing-controls-v1.py","framework/original-transaction-controls.py","069b47d9054d580fd217fb04614b8020fe50cf956c3587c29d74c2b8d9b3f0d6"),
 (CONTROLLER,"execution/controller.py",CONTROLLER_SHA),
 (C/"check-logsoftmax1257-runtime-native-controller-v2.py","execution/source-controls.py","fa17b090548916ce9295864da8000778fd8ac79a8f71592ba6c31eb9ac4815d4"),
 (C/"nativeops-logsoftmax1257-aa83-source-and-native-launch-v2.json","execution/original-launch.json","ad37587ec20489f02c4f9e2cf0f6eb7ce5a06fac1fe46e005d819d8cd79fc96d"),
 (RESTORE,"publication/restore.py",RPIN),(DERIV,"publication/restorer-derivation.json",DPIN),(PARENT,"publication/original-restorer.py",PPIN),
 (Path(__file__).resolve(),"publication/packager.py",args.expected_self_sha256)]
 for path,name,pin in extras:add(path,name,"complete_framework_or_original_launch",pin)
 witness=dict(schema=SCHEMA+".control-fixture-inventory",rows=excluded,
  fixture_bytes_in_archive=False,all_original_fixture_paths_untouched=True,
  description="Complete content identity/type/mode/link-text census of intentionally mutated test fixtures; their bytes and link topology are not restored by this document packet.")
 dump(P/"excluded-control-fixtures.json",witness);add(P/"excluded-control-fixtures.json","scope/excluded-control-fixtures.json","explicit_scope_witness")
 originals.sort(key=lambda x:x["path"])
 catalog=dict(schema=SCHEMA,files=originals,files_count=len(originals),original_bytes=sum(r["bytes"]for r in originals),
  source_sha256=SOURCE,functions=1257,production_files=15,actual_runtime_source_gate_completed=True,
  physical_source_inputs_listed=1795,original_physical_input_identities=1758,
  complete_source_input_identities_included=True,physical_source_inputs_archive_included=False,
  control_fixture_bytes_archive_included=False,source_recomputations=2,old_runtime_deadline_seconds=1800,reference_deadline_seconds=300,
  complete_runtime_executed_by_this_package=False,owner_protocol_qualified=False,autograd_qualified=False,
  native_qualification_transferred=False,actual_source_job="1a266ce8262-10ced-a9a1",
  actual_controller_control_job="1a266def9db-10ced-aa75",actual_native_launch_job="1a266dfc26e-10ced-aa83",
  native_execution_result_included=False,directories=directories)
 catraw=enc(catalog);write(P/"originals-manifest.json",catraw)
 bio=io.BytesIO()
 with tarfile.open(fileobj=bio,mode="w",format=tarfile.USTAR_FORMAT)as tar:
  for row in originals+[dict(path="MANIFEST.json",mode=0o600)]:
   raw=catraw if row["path"]=="MANIFEST.json"else contents[row["path"]]
   info=tarfile.TarInfo(row["path"]);info.size=len(raw);info.mode=row["mode"];info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;tar.addfile(info,io.BytesIO(raw))
 tarraw=bio.getvalue();compressed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6);parts=[]
 for i,start in enumerate(range(0,len(compressed),9000000)):
  raw=compressed[start:start+9000000];name="parts/complete-scoped-input-source.tar.xz.part"+str(i).zfill(4)
  write(P/name,raw);parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema=SCHEMA+".archive-index",catalog_sha256=sha(catraw),archive_bytes=len(compressed),archive_sha256=sha(compressed),tar_bytes=len(tarraw),tar_sha256=sha(tarraw),parts=parts)
 dump(P/"parts-index.json",index);write(P/"restore.py",read(RESTORE,RPIN))
 argv=[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--catalog",str(P/"originals-manifest.json"),"--expected-catalog-sha256",sha(catraw),"--index",str(P/"parts-index.json"),"--expected-index-sha256",sha(enc(index)),"--output",str(P/"recovered"),"--report",str(P/"roundtrip-report.json")]
 started=time.monotonic();done=subprocess.run(argv,capture_output=True,timeout=600)
 write(P/"restore.stdout",done.stdout);write(P/"restore.stderr",done.stderr)
 dump(P/"restore-process.json",dict(argv=argv,exit_code=done.returncode,seconds=time.monotonic()-started,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(done.stdout),stderr_bytes=len(done.stderr),stdout_sha256=sha(done.stdout),stderr_sha256=sha(done.stderr)))
 need(done.returncode==0 and not done.stderr,"actual complete document restoration")
 for row in originals:
  live=Path(row["source_path"]);restored=P/"recovered"/row["path"]
  need(read(restored,row["sha256"])==read(live,row["sha256"])and stat.S_IMODE(restored.stat().st_mode)==row["mode"]==stat.S_IMODE(live.stat().st_mode),"all included complete original bytes and modes")
 for row in directories.values():
  for rel in row["selected_files"]:read(Path(row["path"])/rel)
  for witness_row in row["excluded_fixture_witnesses"]:need(snapshot(Path(witness_row["path"]))==witness_row,"entire omitted fixture identity unchanged")
 for path,row in input_identities.items():
  raw=read(Path(path),row["sha256"])
  need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"all1795 complete live input bytes independently reread at package close")
 for name in census(Q):pub((Q/name).relative_to(R).as_posix(),read(Q/name),str(Q/name))
 small=[
 (S,"source",["report.json","actual-terminal-and-output.json","local-report.json"]),
 (B/"logsoftmax1257-runtime-scoped-input-install-v2","installation",["report.json","actual-terminal-and-output.json"]),
 (guard,"controller-controls",["report.json","actual-terminal-and-output.json"]),
 (B/"logsoftmax1257-runtime-input-sharing-complete-comparison-v1","equivalence",["report.json"]),
 (B/"logsoftmax1257-runtime-input-sharing-controls-v1","transaction-controls",["report.json"])]
 for root,sub,names in small:
  for name in names:pub(E+"/"+sub+"/"+name,read(root/name),str(root/name))
 for path,name,pin in extras:pub(E+"/"+name,read(path,pin),str(path))
 for name in("originals-manifest.json","parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr","excluded-control-fixtures.json"):
  pub(E+"/"+name,read(P/name),str(P/name))
 for part in parts:pub(E+"/"+part["path"],read(P/part["path"],part["sha256"]),str(P/part["path"]))
 description="""# Complete scoped-input source admission for the 1,257-function runtime

The 15 production files explicitly derive the original seven-file runtime gate. The HIA and full runtime ELF remain 7b29179f and 0c748a2a. All 462 original cases, 243 backward cases, 37 protocol controls, three allocation-failure recoveries and 465 sessions remain unchanged. Whole-file inverses recover the original runner, source-input engine, and control generator. The original seven production files were not edited.

Original SOURCE a535 took 2453.586 seconds; its original 47 controls used about 0.34 seconds in the earlier preparation. The bounded 90-second profile identified repeated complete input ancestry rather than numerical work. The independent full comparison a891 executed the optimized original admission in 416.538 seconds, capturing exactly the old 1,758 input identities and reconstructing the complete 800-function source and full 7.93MB proof byte for byte.

The new engine shares only identical pinned verify_inputs results during one invocation. Every reuse rereads all physical bytes; each close rereads every recorded input. Complete verify_source functions execute every time. No source result, source proof, cross-profile acceptance or cross-process acceptance is cached. Original module and function objects are unchanged. Each derived module/function has a complete byte inverse.

Actual SOURCE a9a1 completed all original 47 refusals, 26 scoped-input refusals with three positives, and 44 additional contract/inverse/capture refusals. It then called the actual runtime profile twice in independent contexts. The complete profiles took 412.154 and 423.586 seconds, each capturing 1,795 inputs and actually executing 56 source verifiers. Both complete proofs and canonical800 files exactly match the original. Total source gate time was 837.095 seconds. Complete original H terminal and 1,630-byte stdout with empty stderr are included unchanged.

The actual native controller guard aa75 passed 37 malformed-completion/deadline controls. The runtime still calls the original supervisor with 1800 seconds; its actual fixed reference still receives 300 seconds; both fresh complete profiles remain inside that runtime command. The outer controller allows at most 600 seconds for the original parallel-v3 lock and 60 seconds for bookkeeping. It does not precompute admission for runtime credit. One native execution aa83 was launched; only its immutable launch and controller are in this source packet. No native, Tensor, Owner, autograd or full runtime result is granted here.

The archive restores every declared document byte and mode. It includes all 15 new and seven old production files, complete source proofs and canonical source for both executions, the full 1,795 identity map, the original 1,758 map/proof, full generation/inverse scripts, completed source diagnostics and authority, and the controller guard. It does not copy all 1,795 transitive physical source files. Intentionally mutated temporary control fixtures remain in their original locations: their complete path/type/mode/content-hash/link-text census is included, but their bytes and symlink/hardlink topology are not part of the restored document packet. All 1,795 physical input bytes are independently reread during packing. Packing starts no source qualification, compiler, Torch, native or cold build, and restoring executes no restored artifact.
"""
 pub(E+"/README.md",description.encode())
 rows=[payload[k]for k in sorted(payload)];binary_paths={E+"/"+x["path"]for x in parts};entries=[];inline=[];binary=[]
 for row in rows:
  raw=read(Path(row["physical_path"]),row["sha256"]);e=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_paths:e["sha"]=row["git_blob_sha1"];binary.append(e)
  else:e["content"]=raw.decode();inline.append(e)
  entries.append(e)
 manifest=dict(schema=SCHEMA+".publication",files=rows,files_count=len(rows),production_files=15,source_sha256=SOURCE,functions=1257,
  actual_source_job="1a266ce8262-10ced-a9a1",actual_source_only=True,physical_source_inputs_listed=1795,
  original_physical_input_identities=1758,source_recomputations=2,physical_source_inputs_archive_included=False,
  control_fixture_bytes_archive_included=False,complete_source_input_identities_included=True,
  runtime_result_included=False,native_qualification_transferred=False,
  archive=dict(originals=len(originals),original_bytes=catalog["original_bytes"],bytes=len(compressed),sha256=sha(compressed),catalog_sha256=sha(catraw)))
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 final=dict(status="PASS_COMPLETE_SCOPED_INPUT_SOURCE_PUBLICATION_ONLY",production_files=15,publication_files=len(rows),inline_files=len(inline),binary_files=len(binary),
  complete_declared_files=len(originals),complete_declared_bytes=catalog["original_bytes"],physical_source_inputs_listed=1795,
  all1795_physical_input_bytes_reread=True,physical_source_inputs_archive_included=False,control_fixture_bytes_archive_included=False,
  archive_bytes=len(compressed),archive_sha256=sha(compressed),catalog_sha256=sha(catraw),index_sha256=sha(enc(index)),
  manifest_bytes=len(enc(manifest)),manifest_sha256=sha(enc(manifest)),tree_entries_bytes=len(enc(entries)),tree_entries_sha256=sha(enc(entries)),
  all_declared_originals_restored_bytes_modes_equal=True,actual_source_refusals=117,actual_source_positives=3,actual_controller_refusals=37,
  independent_actual_source_profiles=2,old_runtime_deadline_seconds=1800,reference_deadline_seconds=300,
  new_source_gate_executed=False,new_compiler_executed=False,new_native_executed=False,new_Torch_executed=False,
  whole_restorer_inverse=True,runtime_qualification_granted=False)
 dump(P/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--expected-self-sha256",required=True);args=ap.parse_args()
 try:main(args)
 except BaseException as error:
  if P.is_dir()and not(P/"failure.json").exists():dump(P/"failure.json",dict(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),new_native_executed=False))
  raise

#!/usr/bin/env python3
"""Finish the existing verified source archive publication using the original physical input reader."""
import argparse,ast,hashlib,json,stat,sys,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
OLD=B/"publication-logsoftmax1257-runtime-scoped-input-source-v2"
P=B/"publication-logsoftmax1257-runtime-scoped-input-source-v3"
DIAG=B/"logsoftmax1257-publication-recorded-input-identity-diagnosis-v1"
OLD_PACK=C/"prepare-logsoftmax1257-runtime-scoped-input-publication-v2.py"
OLD_SHA="115964dfcf3580fda0119e5d197272df69b22da68480616624d0b143d9d67a91"
def main(a):
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 oldraw=OLD_PACK.read_bytes();assert hashlib.sha256(oldraw).hexdigest()==OLD_SHA
 old=types.ModuleType("immutable_scoped_source_original_packager");old.__file__=str(OLD_PACK)
 exec(compile(oldraw,str(OLD_PACK),"exec",dont_inherit=True,optimize=0),old.__dict__)
 read,sha,git,enc,need=old.read,old.sha,old.git,old.enc,old.need
 selfraw=read(Path(__file__).resolve(),a.expected_self_sha256)
 catalograw=read(OLD/"originals-manifest.json","ecedf6a0f47009e62b3ed0eddcfef9d1bd4046c6647df5283c11c494d6f01f28")
 indexraw=read(OLD/"parts-index.json","832fe7c5d7479bb6a8c102d96efba5d86d2211e50bf7962bb015fe6509ed1355")
 restoredraw=read(OLD/"roundtrip-report.json","183f2055a0bc947c88ad9b310e4a19f3a86796c4024852a21a74486db44f2b7a")
 cat,index,rr=map(json.loads,(catalograw,indexraw,restoredraw))
 need(cat["schema"]==old.SCHEMA and cat["files_count"]==len(cat["files"])==107
  and cat["original_bytes"]==53136939 and cat["source_recomputations"]==2
  and cat["control_fixture_bytes_archive_included"]is False and cat["physical_source_inputs_archive_included"]is False,"complete fixed original document census")
 need(rr["all_original_modes_and_bytes_equal"]is True and rr["files"]==107 and rr["tar_members"]==108
  and rr["archive_sha256"]==index["archive_sha256"]=="b00fc6ecf087b7abef17c2528455f5368e26fd913e1d9a5c3157d3f35d2e7ecc"
  and rr["catalog_sha256"]==sha(catalograw)and rr["index_sha256"]==sha(indexraw),"actual completed original restoration")
 restore_process=json.loads(read(OLD/"restore-process.json"))
 need(restore_process["exit_code"]==0 and restore_process["stdout_EOF"]is True and restore_process["stderr_EOF"]is True
  and restore_process["stderr_bytes"]==0 and json.loads(read(OLD/"restore.stdout"))==rr
  and read(OLD/"restore.stderr")==b"","complete actual restoration process")
 for row in cat["files"]:
  original=read(Path(row["source_path"]),row["sha256"])
  restored=read(OLD/"recovered"/row["path"],row["sha256"])
  need(original==restored and len(original)==row["bytes"]
   and stat.S_IMODE(Path(row["source_path"]).stat().st_mode)==row["mode"]==stat.S_IMODE((OLD/"recovered"/row["path"]).stat().st_mode),"all107 complete live/restored originals and modes")
 raw_parts=[]
 for part in index["parts"]:
  raw=read(OLD/part["path"],part["sha256"]);need(len(raw)==part["bytes"]and git(raw)==part["git_blob_sha1"],"entire actual original compressed part")
  raw_parts.append(raw)
 need(len(b"".join(raw_parts))==index["archive_bytes"]==2193584 and sha(b"".join(raw_parts))==index["archive_sha256"],"unchanged already-restored original compressed archive")
 failure=json.loads(read(OLD/"failure.json","1bf621674fa36dc468fccda412d256db4f35fb6664360ce01de934acc3bac571"))
 failed=json.loads(read(OLD/"actual-terminal-and-output.json","cd815e9777fe2ade26f830abfea4b097aa53834e64b9db18018858d79eb19b9d"))
 fs=old.unwrap(failed["terminal"]);fo=old.unwrap(failed["output"])
 need(failed["job_id"]==fs["job_id"]==fo["job_id"]=="1a266e45afa-10ced-aab8"
  and fs["state"]=="failed"and type(fs["exit_code"])is int and fs["exit_code"]==1
  and fs["output_complete"]is True and fs["output_durable"]is True and fs["terminal_publication_confirmed"]is True
  and failure["error"]=="canonical single-link original"and failure["new_native_executed"]is False,"actual prior packager failure preserved")
 for name in("stdout","stderr"):
  b=bytes.fromhex(fo[name]["bytes_hex"])
  need(fo[name]["offset"]==0 and fo[name]["eof"]is True and fo[name]["next_offset"]==fo[name]["size"]==len(b)
   and fs["log_bytes"][name]==dict(seen=len(b),stored=len(b))and fo[name]["text"].encode()==b,"complete original failed logs")
 dr=json.loads(read(DIAG/"report.json","5c6edb1b6941e23404736e2be5afac00d939d87c6793eea69da9d647306aaa50"))
 da=json.loads(read(DIAG/"actual-terminal-and-output.json","dd869619f9a7df7d3b05a34b3786d85a1bc823ba6a81ee7534a499d00f2cb213"))
 old.terminal(old.unwrap(da["terminal"]),old.unwrap(da["output"]),"1a266e5ae9d-10ced-aacb")
 need(json.loads(old.unwrap(da["output"])["stdout"]["text"])==dr and dr["all_exact_original_predicates_pass"]is True
  and dr["original_recorded_complete_map_equal"]is True and dr["input_files"]==1795,"actual complete original input reader diagnostic")
 # Exact complete original class and require function are executed in a new private namespace.
 # This does not alter any frozen input predicate or substitute a weaker source admission.
 runner=read(old.Q/"run.py","67c576c1a10ecc6c7901ddb2042cf4251755f8335e70108a98896b358f138760")
 lines=runner.decode().splitlines(keepends=True);nodes={n.name:n for n in ast.parse(runner).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 selected={name:"".join(lines[nodes[name].lineno-1:nodes[name].end_lineno])for name in("require","Inputs")}
 need(sha(selected["Inputs"].encode())==dr["whole_original_Inputs_sha256"]=="0ac312206b836e10ee726ed754a5e6e9800cbc239881e02f9e674676daea1198"
  and sha(selected["require"].encode())==dr["whole_original_require_sha256"]=="b509d6553af67925b691064575cc6a44ff58a39778fa364f77eabee150bc6c55","whole exact original read predicates")
 selectedraw=(selected["require"]+"\n"+selected["Inputs"]).encode()
 need(selectedraw==read(DIAG/"original-Inputs.py","6020247a8ebb98b2b2a239eeb8bbe6afa8b9e81bb9058d1eaa9cd29df113df5b"),"entire actual class source reproduced")
 env=dict(Path=Path,stat=stat,sha=sha);exec(compile(selectedraw,str(old.Q/"run.py"),"exec",dont_inherit=True,optimize=0),env)
 imraw=read(old.S/"profile-1/input-manifest.json","7d7e7efd4ddcceb1ddde757217ecd5cee3eadf6790076bc467d93604af117819");values=json.loads(imraw)
 need(imraw==read(old.S/"profile-2/input-manifest.json",sha(imraw))and len(values)==1795,"two complete actual input manifests")
 capture=env["Inputs"]();exceptions=[]
 for path,row in values.items():
  p=Path(path);s=p.lstat();raw=capture.bind(p,row["sha256"])
  need(len(raw)==row["bytes"]and stat.S_IMODE(s.st_mode)==row["mode"],"all recorded complete bytes and modes")
  if p.resolve(strict=True)!=p or s.st_nlink!=1 or not stat.S_ISREG(s.st_mode):
   exceptions.append(dict(path=path,canonical_path=str(p.resolve(strict=True)),regular=stat.S_ISREG(s.st_mode),symlink=p.is_symlink(),nlink=s.st_nlink,bytes=len(raw),mode=stat.S_IMODE(s.st_mode),sha256=sha(raw)))
 capture.finish();need(capture.files==values and exceptions==dr["stricter_packager_identity_exceptions"],"entire original input predicates and exact exception set")
 need(exceptions==[dict(path=str(R/"build/pytorch-reference-wheel.whl"),canonical_path=str(R/"build/pytorch-reference-wheel.whl"),
  regular=True,symlink=False,nlink=4,bytes=209530490,mode=0o600,
  sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")],"only already-recorded fixed official wheel hardlinks; no archive links admitted")
 source_controller=types.ModuleType("actual_source_completion_read_only");source_controller.__file__=str(old.CONTROLLER)
 exec(compile(read(old.CONTROLLER,old.CONTROLLER_SHA),str(old.CONTROLLER),"exec",dont_inherit=True,optimize=0),source_controller.__dict__)
 source=source_controller.source_admission(read(old.S/"report.json",old.REPORT),read(old.S/"actual-terminal-and-output.json",old.AUTHORITY))
 P.mkdir();payload={};E=old.E
 def pub(name,raw,origin):
  need(name not in payload and not name.startswith("/")and ".."not in Path(name).parts,"unique publication path")
  target=P/"payload"/name;old.write(target,raw)
  payload[name]=dict(path=name,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(target),original_source=str(origin) if origin is not None else None)
 for name in old.census(old.Q):pub((old.Q/name).relative_to(R).as_posix(),read(old.Q/name),old.Q/name)
 small=[
 (old.S,"source",["report.json","actual-terminal-and-output.json","local-report.json"]),
 (B/"logsoftmax1257-runtime-scoped-input-install-v2","installation",["report.json","actual-terminal-and-output.json"]),
 (B/"logsoftmax1257-runtime-native-controller-controls-v2","controller-controls",["report.json","actual-terminal-and-output.json"]),
 (B/"logsoftmax1257-runtime-input-sharing-complete-comparison-v1","equivalence",["report.json"]),
 (B/"logsoftmax1257-runtime-input-sharing-controls-v1","transaction-controls",["report.json"])]
 for root,sub,names in small:
  for name in names:pub(E+"/"+sub+"/"+name,read(root/name),root/name)
 for row in cat["files"]:
  if row["path"].startswith(("framework/","execution/","publication/")):pub(E+"/"+row["path"],read(Path(row["source_path"]),row["sha256"]),row["source_path"])
 for name in("originals-manifest.json","parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr","excluded-control-fixtures.json"):
  pub(E+"/"+name,read(OLD/name),OLD/name)
 for part in index["parts"]:pub(E+"/"+part["path"],read(OLD/part["path"],part["sha256"]),OLD/part["path"])
 for name in("failure.json","actual-terminal-and-output.json"):pub(E+"/publication-original-failure/"+name,read(OLD/name),OLD/name)
 for name in("report.json","original-Inputs.py","actual-terminal-and-output.json"):pub(E+"/physical-input-reader/"+name,read(DIAG/name),DIAG/name)
 diagnosis=C/"diagnose-logsoftmax1257-publication-recorded-input-identity-v1.py"
 pub(E+"/physical-input-reader/diagnose.py",read(diagnosis,"d00d1c21627c5b44bd9b014debb4d55cb9b6f90235738734dfecf338089d7dca"),diagnosis)
 pub(E+"/publication/finish-existing-verified-archive-v3.py",selfraw,Path(__file__).resolve())
 note=dict(schema=old.SCHEMA+".publication-completion-v3",original_failed_packager_sha256=OLD_SHA,
  original_failed_job="1a266e45afa-10ced-aab8",original_failure_retained=True,
  original_archive_repacked=False,new_archive_restore_executed=False,original_restore_succeeded=True,
  original_catalog_sha256=sha(catalograw),original_index_sha256=sha(indexraw),original_archive_sha256=index["archive_sha256"],
  all107_complete_live_and_restored_bytes_modes_equal=True,complete_original_Inputs_function_sha256=dr["whole_original_Inputs_sha256"],
  physical_inputs_rechecked=1795,original_complete_map_equal=True,original_source_gate_repeated=False,
  exact_official_wheel_hardlink_identity=exceptions[0],archive_remains_regular_single_link=True,
  all_original_numerical_predicates_unchanged=True,source_profiles_remain_inside_runtime_deadline=True,
  whole_runtime_timeout_seconds=1800,reference_timeout_seconds=300,new_native_executed=False,new_Torch_executed=False,
  new_compiler_executed=False,new_cold_started=False,runtime_qualification_granted=False)
 old.dump(P/"completion-report.json",note);pub(E+"/publication/completion-report-v3.json",enc(note),P/"completion-report.json")
 description="""# Scoped-input source verification for the complete 1,257-function runtime

This SOURCE packet includes all 15 production files, every whole runner/engine/control inverse, all seven unchanged previous production files in the archive, and complete actual source evidence. The HIA and full runtime ELF remain 7b29179f / 0c748a2a.

Actual a9a1 performed 117 source refusal controls and three positives, then two independent complete runtime profiles in 412.154 and 423.586 seconds. Total source gate time was 837.095 seconds. Each profile read 1,795 physical inputs, including the exact original 1,758 identities, executed 56 complete source verifiers, and reproduced the entire original canonical800 and 7.93MB proof byte for byte. Only verify_inputs results may be reused inside one invocation, with complete byte rereads. No source-proof, cross-profile or cross-process acceptance is cached. Original objects and all numerical/reference/Owner predicates are unchanged.

The actual native controller guard aa75 passed 37 additional malformed-completion and deadline checks. The complete original462 /243 backward /37 protocol /3 allocation-recovery /465-session runtime still runs under the original1800-second supervisor and original300-second reference deadline. Both full source profiles remain inside that command. The separate outer lock wait is capped at600 seconds. This packet records the immutable aa83 launch, not a runtime result. No Tensor/Owner/autograd qualification is granted here.

The first packager aab8 actually restored all107 declared documents (53,136,939 bytes) and verified every byte/mode. Its extra final physical-input reread then failed because its newly added single-link requirement rejected the already-recorded official wheel, which has four hard links. The original frozen Inputs class allows this regular, non-symlink file and pins all209,530,490 bytes. The failure and complete original H logs are preserved. Diagnostic aacb actually ran the exact whole original Inputs class over all1,795 files, including a final full reread, with an identical map. The sole exception to the packager-only restriction is fully pinned by path, mode, count and SHA256.

This completion layer reuses the unchanged2,193,584-byte archive and its actual successful restoration; it does not recompress, replace, or invent source qualification. It compares all107 live/restored documents again and performs all1,795 complete physical input reads using the exact original Inputs class. The archive itself continues to contain only regular single-link restored documents.

All complete proofs, canonical sources and full identity maps are included. The transitive1,795 physical source files are not all copied. Intentionally corrupted temporary control fixtures are represented by a full path/type/mode/link-text/content-hash census, not by restored bytes or link topology. Their original files remain unchanged. Native outputs are separate, and no numerical result is transferred.
"""
 pub(E+"/README.md",description.encode(),None)
 rows=[payload[k]for k in sorted(payload)];binary_names={E+"/"+x["path"]for x in index["parts"]};entries=[];inline=[];binary=[]
 for row in rows:
  raw=read(Path(row["physical_path"]),row["sha256"]);item=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_names:item["sha"]=row["git_blob_sha1"];binary.append(item)
  else:item["content"]=raw.decode();inline.append(item)
  entries.append(item)
 manifest=dict(schema=old.SCHEMA+".publication-v3",files=rows,files_count=len(rows),production_files=15,
  source_sha256=old.SOURCE,functions=1257,actual_source_only=True,actual_source_job="1a266ce8262-10ced-a9a1",
  original_failed_packager_preserved=True,physical_source_inputs_listed=1795,
  physical_source_inputs_archive_included=False,control_fixture_bytes_archive_included=False,
  runtime_result_included=False,native_qualification_transferred=False,
  archive=dict(originals=107,original_bytes=53136939,bytes=2193584,sha256=index["archive_sha256"],catalog_sha256=sha(catalograw)))
 for name,value in[("publication-manifest.json",manifest),("tree-entries.json",entries),("inline-entries.json",inline),("binary-entries.json",binary)]:old.dump(P/name,value)
 final=dict(status="PASS_COMPLETE_SCOPED_INPUT_SOURCE_PUBLICATION_V3_ONLY",
  production_files=15,publication_files=len(rows),inline_files=len(inline),binary_files=len(binary),
  complete_archive_originals=107,complete_archive_original_bytes=53136939,archive_bytes=2193584,
  archive_sha256=index["archive_sha256"],catalog_sha256=sha(catalograw),index_sha256=sha(indexraw),
  actual_source_refusals=117,actual_source_positives=3,actual_controller_refusals=37,actual_source_profiles=2,
  all1795_original_inputs_reread=True,source_files_changed=False,native_executed=False,Torch_executed=False,
  compiler_executed=False,runtime_qualification_granted=False,
  manifest_bytes=len(enc(manifest)),manifest_sha256=sha(enc(manifest)),tree_entries_bytes=len(enc(entries)),tree_entries_sha256=sha(enc(entries)))
 old.dump(P/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--expected-self-sha256",required=True);main(ap.parse_args())

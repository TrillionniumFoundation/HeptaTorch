#!/usr/bin/env python3
"""Prepare immutable publication objects for completed RReLU and Rsqrt SOURCE bindings only."""
import argparse,hashlib,io,json,lzma,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
P=B/"publication-exact1247-rrelu-rsqrt-source-completions-v1"
I=B/"exact1247-rrelu-rsqrt-completion-publication-inputs-v1/inventory.json"
IPIN="699ad156ee95440bdcaed1bc31b829c6a5ce3ba90e5037c7a3681ba5728294bc"
OLD=B/"continuation-inputs/prepare-exact1247-expm-source-increment-v1.py"
OLDPIN="d93fac4d4507d278ee35a85ae6aed58ebb691c8587ea8dd7226ba491b254a279"
RESTORE=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-exact1247-rrelu-rsqrt-source-increment-v1.py");RPIN="d54df11d4596470f214a8b91d320edded5aca373050b9c62d03523621f064f18"
RESTORE_DERIV=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-exact1247-rrelu-rsqrt-source-increment-v1-derivation.json");DPIN="347089a4543da0a4527aa9b0f58ad978884628769f6cec7df88645565bdff342"
E="evidence/exact1247-rrelu-rsqrt-source-completions-v1"
SCHEMA="heptatorch.exact1247.rrelu-rsqrt-source-increment.v1"
oldraw=OLD.read_bytes();assert hashlib.sha256(oldraw).hexdigest()==OLDPIN
old={"__name__":"whole_original_expm_publication_primitives","__file__":str(OLD)}
exec(compile(oldraw,str(OLD),"exec"),old)
need,sha,git,enc,read,write,dump,census=[old[n]for n in("need","sha","git","enc","read","write","dump","census")]
def unwrap(x):
 need(x.get("isError",False)is False and len(x["content"])==1 and x["content"][0]["type"]=="text","whole original raw H text")
 return json.loads(x["content"][0]["text"])
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated publication only")
 selfraw=read(Path(__file__).resolve(),a.expected_self_sha256);inventory=json.loads(read(I,IPIN))
 need(read(OLD,OLDPIN)==oldraw,"whole original read/census/archive helper source unchanged")
 need(set(inventory["production"])=={"rrelu","rsqrt-main","rsqrt-resources"}and set(inventory["source_outputs"])=={"rrelu","rsqrt"},"exact completed families")
 maps={};reports={};proofs={};actual_jobs={}
 for role,row in inventory["source_outputs"].items():
  root=Path(row["directory"]);rr=read(root/"report.json",row["report_sha256"]);report=json.loads(rr)
  auth=json.loads(read(root/"root-actual-terminal-and-output-v1.json",row["authority_sha256"]))
  need(auth["complete_report"]["text"].encode()==rr and auth["source_only"]is True and auth["native_numerical_or_resource_acceptance"]is False,"actual whole report and SOURCE boundary")
  terminal=unwrap(auth["status_result"]);output=unwrap(auth["output_result"])
  need(terminal["job_id"]==output["job_id"]==row["job_id"]==auth["job_id"] and terminal["state"]=="succeeded" and type(terminal["exit_code"])is int and terminal["exit_code"]==0,"actual same successful job")
  for k in("output_complete","output_durable","terminal_publication_confirmed"):need(terminal[k]is True,"complete original terminal")
  for k in("timed_out","cancelled"):need(terminal[k]is False,"no concealed timeout or cancel")
  for channel in("stdout","stderr"):
   s=output[channel];raw=bytes.fromhex(s["bytes_hex"])
   need(raw==s["text"].encode()and s["offset"]==0 and s["eof"]is True and s["next_offset"]==s["size"]==len(raw),"complete original stream")
   need(terminal["log_bytes"][channel]=={"seen":len(raw),"stored":len(raw)}and terminal["log_synced"][channel]is True and terminal["log_truncated"][channel]is False and terminal["log_errors"][channel]is None,"actual durable logs")
  need(output["stderr"]["size"]==0 and report["source_sha256"]=="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6" and report["functions"]==1247 and report["native_executed"]is False and report["numerical_qualification_transferred"]is False,"fixed mathematical source only")
  need(census(root)==sorted(x["name"]for x in row["files"]),"entire completed output directory unchanged")
  name="sealed/recursive-source-inputs.json"if role=="rrelu"else"source800/source-inputs.json"
  maps[role]={"path":root/name,"raw":read(root/name)};maps[role]["rows"]=json.loads(maps[role]["raw"])
  proofs[role]="sealed/actual-source-inverse.json"if role=="rrelu"else"source800/profile-compatible-proof.json"
  need(sha(read(root/proofs[role]))=="d2bcab7447fa929c1e5ddb6ea2396b3190d6044260e13b6f83531be5c286f768","same whole actually sealed bridge proof")
  reports[role]=report;actual_jobs[role]=row["job_id"]
 need(reports["rrelu"]["source_refusals"]==5452 and reports["rrelu"]["new_explicit_proof_refusals"]==26 and reports["rrelu"]["new_explicit_contract_refusals"]==14 and reports["rrelu"]["original_protocol_refusals"]==11,"complete original RReLU source gates")
 need(reports["rsqrt"]["original_main_source_controls"]==77 and reports["rsqrt"]["original_resource_source_controls"]==99 and reports["rsqrt"]["reference_metadata_refusals"]==16 and reports["rsqrt"]["original_source_protocol_refusals"]==11 and reports["rsqrt"]["original_profile_predicate_refusals"]==2,"complete original Rsqrt source gates")
 need(len(maps["rsqrt"]["rows"])==reports["rsqrt"]["full800_source_gate"]["complete_inputs"]==1619,"all original Rsqrt source identities")
 P.mkdir(mode=0o700,exist_ok=False);(P/"payload").mkdir();(P/"parts").mkdir()
 originals=[];contents={};seen=set();payload={};source_census={}
 def add(path,name,role):
  need(str(path)not in seen and name not in contents,"unique original path")
  raw=read(path);seen.add(str(path));contents[name]=raw
  originals.append(dict(path=name,source_path=str(path),role=role,bytes=len(raw),mode=stat.S_IMODE(path.lstat().st_mode),sha256=sha(raw),git_blob_sha1=git(raw)))
  return raw
 def pub(path,raw,origin=None):
  need(path not in payload,"unique publication path");dest=P/"payload"/path;write(dest,raw)
  payload[path]=dict(path=path,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(dest),original_source=origin)
 for role,row in sorted(inventory["production"].items()):
  root=Path(row["directory"]);names=census(root);need(names==sorted(x["name"]for x in row["files"]),"every complete source filename")
  c=json.loads(read(root/"source-contract.json",row["contract_sha256"]));need(set(names)==set(c["local_inputs"])|{"source-contract.json"},"complete frozen source contract closure")
  pins={x["name"]:x for x in row["files"]};source_census[role]=dict(directory=str(root),files=names)
  for name in names:
   raw=read(root/name,pins[name]["sha256"]);need(len(raw)==pins[name]["bytes"]and stat.S_IMODE((root/name).lstat().st_mode)==pins[name]["mode"],"whole immutable production input")
   if name!="source-contract.json":need(c["local_inputs"][name]==sha(raw),"original local source pin")
   add(root/name,"production/"+root.name+"/"+name,"complete_frozen_production")
   pub((root/name).relative_to(R).as_posix(),raw,str(root/name))
 need(sum(len(x["files"])for x in source_census.values())==89,"RReLU41 original plus contract and Rsqrt27 plus20")
 omitted=[]
 for role,row in sorted(inventory["source_outputs"].items()):
  root=Path(row["directory"])
  for item in row["files"]:
   name=item["name"];path=root/name
   if role=="rsqrt"and name.startswith("source800/source-inputs/"):
    raw=read(path);digest=sha(raw)
    need(path.name==digest+".bin"and len(raw)==item["bytes"],"entire unarchived snapshot byte identity")
    matching=[r for r in maps["rsqrt"]["rows"].values()if r["snapshot"]=="source-inputs/"+path.name]
    need(matching and all(r["sha256"]==digest and r["bytes"]==len(raw)for r in matching),"omitted snapshot fully covered by original complete input map")
    omitted.append(dict(path=str(path),relative_path=name,bytes=len(raw),sha256=digest,mode=stat.S_IMODE(path.lstat().st_mode),source_input_references=len(matching)))
    continue
   raw=add(path,"source-output/"+role+"/"+name,"all_completed_source_records_except_redundant_physical_snapshots")
   need(len(raw)==item["bytes"]and stat.S_IMODE(path.lstat().st_mode)==item["mode"],"original complete source output metadata")
 for path,name in((Path(__file__).resolve(),"publication/packager.py"),(OLD,"publication/original-publication-helpers.py"),(RESTORE,"publication/restore.py"),(RESTORE_DERIV,"publication/restorer-derivation.json"),(I,"publication/captured-complete-inventory.json"),(I.parent/"report.json","publication/verified-source-census-report.json"),(B/"continuation-inputs/inspect-exact1247-rrelu-rsqrt-completed-source-v1.py","publication/source-census-verifier.py"),(B/"continuation-inputs/prepare-exact1247-rsqrt-original-gates-recovery-v2.py","publication/original-rsqrt-source-controller.py")):
  add(path,name,"complete_source_or_publication_framework")
 need(read(RESTORE,RPIN)==contents["publication/restore.py"]and read(RESTORE_DERIV,DPIN)==contents["publication/restorer-derivation.json"],"exact explicit restorer derivation")
 deriv=json.loads(contents["publication/restorer-derivation.json"]);rest=contents["publication/restore.py"].decode()
 for e in reversed(deriv["edits"]):
  need(rest.count(e["after"])==e["count"]==1,"complete original restorer inverse multiplicity")
  rest=rest.replace(e["after"],e["before"])
 need(rest==deriv["whole_original_restorer"]and sha(rest.encode())==deriv["original_sha256"],"whole original path/type/mode/SHA guards unchanged")
 dump(P/"unarchived-physical-source-snapshots.json",dict(schema=SCHEMA+".omitted-snapshots",files=omitted,files_count=len(omitted),bytes=sum(x["bytes"]for x in omitted),all_whole_bytes_verified_against_original_source_map=True,physical_contents_in_this_archive=False))
 add(P/"unarchived-physical-source-snapshots.json","publication/unarchived-physical-source-snapshots.json","explicit_excluded_snapshot_identity_manifest")
 originals.sort(key=lambda x:x["path"]);need(len(originals)<1000 and sum(x["bytes"]for x in originals)<100000000,"bounded complete source increment")
 catalog=dict(schema=SCHEMA,files_count=len(originals),original_bytes=sum(x["bytes"]for x in originals),files=originals,source_sha256="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6",functions=1247,production_files=89,production_directory_census=source_census,physical_source_inputs_listed={r:len(x["rows"])for r,x in maps.items()},physical_source_input_manifests={r:dict(path=str(x["path"]),bytes=len(x["raw"]),sha256=sha(x["raw"]))for r,x in maps.items()},physical_source_inputs_archive_included=False,native_qualification_transferred=False,actual_source_jobs=actual_jobs,common_bridge_completion_git_commit="130a3371311277e121e44b547921d2dfe91e1fcb")
 catraw=enc(catalog);write(P/"originals-manifest.json",catraw)
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT)as archive:
  for row in originals+[dict(path="MANIFEST.json",mode=0o600,bytes=len(catraw))]:
   raw=catraw if row["path"]=="MANIFEST.json"else contents[row["path"]]
   member=tarfile.TarInfo(row["path"]);member.size=len(raw);member.mode=row["mode"];member.uid=member.gid=0;member.uname=member.gname="";member.mtime=0
   archive.addfile(member,io.BytesIO(raw))
 tarraw=stream.getvalue();compressed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6);parts=[]
 for number,at in enumerate(range(0,len(compressed),9000000)):
  raw=compressed[at:at+9000000];name="parts/complete-source-records.tar.xz.part"+str(number).zfill(4)
  write(P/name,raw);parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema=SCHEMA+".archive-index",catalog_sha256=sha(catraw),archive_bytes=len(compressed),archive_sha256=sha(compressed),tar_bytes=len(tarraw),tar_sha256=sha(tarraw),parts=parts)
 dump(P/"parts-index.json",index);write(P/"restore.py",read(RESTORE,RPIN))
 argv=[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--catalog",str(P/"originals-manifest.json"),"--expected-catalog-sha256",sha(catraw),"--index",str(P/"parts-index.json"),"--expected-index-sha256",sha(enc(index)),"--output",str(P/"recovered"),"--report",str(P/"roundtrip-report.json")]
 started=time.monotonic();result=subprocess.run(argv,capture_output=True,timeout=300);write(P/"restore.stdout",result.stdout);write(P/"restore.stderr",result.stderr)
 dump(P/"restore-process.json",dict(argv=argv,exit_code=result.returncode,seconds=time.monotonic()-started,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr),stdout_EOF=True,stderr_EOF=True))
 need(result.returncode==0 and not result.stderr,"actual whole declared restore")
 for row in originals:need(read(P/"recovered"/row["path"],row["sha256"])==read(Path(row["source_path"]),row["sha256"])and stat.S_IMODE((P/"recovered"/row["path"]).lstat().st_mode)==row["mode"],"all restored whole original bytes and modes equal live sources")
 for role,c in source_census.items():need(census(Path(c["directory"]))==c["files"],"all production directory censuses unchanged")
 for role,row in inventory["source_outputs"].items():need(census(Path(row["directory"]))==sorted(x["name"]for x in row["files"]),"completed SOURCE output files unchanged")
 for role,row in inventory["source_outputs"].items():
  root=Path(row["directory"])
  for name in("report.json","root-actual-terminal-and-output-v1.json"):pub(E+"/"+role+"/"+name,read(root/name),str(root/name))
  pub(E+"/"+role+"/complete-source-inputs.json",maps[role]["raw"],str(maps[role]["path"]))
  for name in("qualification-contract-inverse.json","installation.json")if role=="rrelu"else("main-identity-derivation.json","resource-identity-derivation.json","resource-reference-metadata-controls.json","prepared-inputs.json"):
   pub(E+"/"+role+"/"+name,read(root/name),str(root/name))
 for name in("originals-manifest.json","parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr","unarchived-physical-source-snapshots.json"):pub(E+"/"+name,read(P/name),str(P/name))
 pub(E+"/packager.py",selfraw,str(Path(__file__).resolve()))
 pub(E+"/restorer-derivation.json",read(RESTORE_DERIV,DPIN),str(RESTORE_DERIV))
 pub(E+"/original-publication-helpers.py",oldraw,str(OLD))
 pub(E+"/complete-census-verifier.py",read(B/"continuation-inputs/inspect-exact1247-rrelu-rsqrt-completed-source-v1.py"),str(B/"continuation-inputs/inspect-exact1247-rrelu-rsqrt-completed-source-v1.py"))
 for part in parts:pub(E+"/"+part["path"],read(P/part["path"],part["sha256"]),str(P/part["path"]))
 text="""# Exact1247 RReLU and Rsqrt source bindings

This increment contains completed SOURCE bindings only. It carries 89 complete production files: 41 unchanged RReLU qualifier inputs plus its actual new candidate contract, 27 Rsqrt main files, and 20 Rsqrt resource files. All three production directories are copied in full and checked against their actual source contracts.

The actual RReLU SOURCE job 1a265c70643-10ced-99d9 completed its original 5,452 source refusals, full source inverse to the original800, and explicit proof controls. The original 1,754 cases, 1,754 first and 1,754 repeated backwards, 116 lifecycle cases, 100 rejection cases, four resource cases, complete 5,056-byte RNG state, and producer/pure-reader comparisons remain fixed.

The actual Rsqrt SOURCE job 1a265c70c75-10ced-99da completed 77 main and 99 resource source refusals, 16 reference metadata refusals, 11 original tuple refusals, two original profile predicate refusals, and a fresh full source inverse to the original800. Its original 13,276 main cases, 13,203 gradient cases, 42 lifecycle cases, four fixed C/F resource cases, budgets, and all numerical and physical comparisons remain fixed.

Both source bindings name the mathematical source 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6 (1,247 functions) through the explicit bridge project 7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a / contract 03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99. Its complete actual9794 completion and bridge records were published in commit130a3371311277e121e44b547921d2dfe91e1fcb.

The archive preserves every declared production file, complete completed SOURCE reports, full proof and input manifests, original child logs, actual original H terminal/output wrappers, preparation and contract inverses, and publication/restoration sources. The manifest and restorer verify every declared byte and original mode, then compare all restored files with unchanged live originals. The complete physical source-input identity maps are included. Redundant physical snapshots under the Rsqrt source800/source-inputs directory are verified and individually listed but their contents are explicitly excluded from this increment; this is not an archive of all transitive source inputs.

No native, resource-OOM, numerical, complete-runtime or cold-build result is transferred by this package. Both original numerical and pure replay gates still require the independently admitted final image. Existing failed/unknown histories and previously published source preparations remain unchanged.
"""
 pub(E+"/README.md",text.encode())
 rows=[payload[k]for k in sorted(payload)];entries=[];inline=[];binary=[]
 binary_names={E+"/"+x["path"]for x in parts}
 for row in rows:
  raw=read(Path(row["physical_path"]),row["sha256"]);entry=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_names:entry["sha"]=row["git_blob_sha1"];binary.append(entry)
  else:entry["content"]=raw.decode("utf-8");inline.append(entry)
  entries.append(entry)
 manifest=dict(schema=SCHEMA+".publication",files=rows,files_count=len(rows),production_files=89,archive=dict(bytes=len(compressed),sha256=sha(compressed),originals=len(originals),original_bytes=catalog["original_bytes"],catalog_sha256=sha(catraw)),source_inputs_listed=catalog["physical_source_inputs_listed"],physical_source_inputs_archive_included=False,native_qualification_transferred=False,actual_source_jobs=actual_jobs)
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 report=dict(status="PASS_COMPLETE_RRELU_RSQRT_SOURCE_COMPLETION_PUBLICATION_ONLY",production_files=89,rrelu_original_files=41,rrelu_actual_contract_files=1,rsqrt_main_files=27,rsqrt_resource_files=20,publication_files=len(rows),inline_files=len(inline),binary_files=len(binary),complete_original_files=len(originals),complete_original_bytes=catalog["original_bytes"],archive_bytes=len(compressed),archive_sha256=sha(compressed),catalog_sha256=sha(catraw),parts_index_sha256=sha(enc(index)),publication_manifest_bytes=len(enc(manifest)),publication_manifest_sha256=sha(enc(manifest)),tree_entries_bytes=len(enc(entries)),tree_entries_sha256=sha(enc(entries)),source_inputs_listed=catalog["physical_source_inputs_listed"],physical_source_inputs_archive_included=False,all_originals_restored_and_live_bytes_modes_equal=True,all_production_censuses_unchanged=True,native_executed=False,Torch_executed=False,source_rerun=False,cold_started=False)
 dump(P/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);args=p.parse_args()
 try:main(args)
 except BaseException as e:
  if P.is_dir()and not(P/"failure.json").exists():dump(P/"failure.json",dict(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),native_executed=False,source_rerun=False))
  raise

#!/usr/bin/env python3
"""Publish complete completed original35 source records without running source or native gates."""
import argparse,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
P=B/"publication-exact1247-original35-source-completion-v1"
I=B/"exact1247-original35-completion-publication-inputs-v1/inventory.json"
IPIN="9386e2a25ef5db9e8d2f2f86fcfe8dbb278b068733e15da6caa4d184ab26c925"
OLD=B/"continuation-inputs/prepare-exact1247-expm-source-increment-v1.py"
OLDPIN="d93fac4d4507d278ee35a85ae6aed58ebb691c8587ea8dd7226ba491b254a279"
RESTORE=B/"continuation-inputs/restore-exact1247-original35-source-increment-v1.py"
RPIN="b6a252f3e4cf0f287d53aee20dbef6b69be4d93ff6b738e5040f5dbc712f1359"
DERIV=B/"continuation-inputs/restore-exact1247-original35-source-increment-v1-derivation.json"
DPIN="0ec50bcc75b65894cba17a40e3f1232329596f936c66682c1128c84df820a010"
DONE=B/"exact1247-original35-source-controls-readback-v1"
SCHEMA="heptatorch.exact1247.original35-source-increment.v1"
E="evidence/exact1247-original35-source-completion-v1"
oldraw=OLD.read_bytes();assert hashlib.sha256(oldraw).hexdigest()==OLDPIN
old={"__name__":"original_frozen_publication_primitives","__file__":str(OLD)}
exec(compile(oldraw,str(OLD),"exec"),old)
need,sha,git,enc,read,write,dump,census=[old[n]for n in("need","sha","git","enc","read","write","dump","census")]
def object_payload(raw):
 v=json.loads(raw)
 if "content"in v:
  need(v["isError"]is False and v["structuredContent"]is None and len(v["content"])==1 and v["content"][0]["type"]=="text","entire original H wrapper")
  return json.loads(v["content"][0]["text"])
 return v
def verify_terminal():
 traw=read(DONE/"authoritative-terminal.json","5a0f1e67662d6c56cd1bdbe247400a81659ddb3bd7b0d3b49ab2646fc801d26f")
 oraw=read(DONE/"authoritative-output.json","449de3495a1a6e40a780dc95f1b2f3c191a986ebce0dda67922c12fef64fc0aa")
 t=object_payload(traw);o=object_payload(oraw)
 need(t["job_id"]==o["job_id"]=="1a265f1afe9-10ced-9bb8" and t["state"]=="succeeded" and type(t["exit_code"])is int and t["exit_code"]==0,"same actual successful SOURCE job")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(t[k]is True,"actual complete durable terminal")
 for k in("timed_out","cancelled"):need(t[k]is False,"no concealed timeout or cancel")
 for channel in("stdout","stderr"):
  row=o[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(raw==row["text"].encode() and row["offset"]==0 and row["next_offset"]==row["size"]==len(raw) and row["eof"]is True,"complete original output bytes")
  need(t["log_bytes"][channel]=={"seen":len(raw),"stored":len(raw)} and t["log_synced"][channel]is True and t["log_truncated"][channel]is False and t["log_errors"][channel]is None,"whole durable output counters")
 need(o["stdout"]["size"]==2460 and o["stderr"]["size"]==0,"original complete success streams")
 rraw=read(DONE/"report.json","9564045a7aadb9b80ab248525aa74a7bbc15790f3606f4662efe0ecdd7cdc1cc");r=json.loads(rraw)
 emissions=[json.loads(line)for line in o["stdout"]["text"].splitlines()]
 last=emissions[-1];need(last["status"]==r["status"]=="PASS_EXACT1247_ORIGINAL35_76_F64_RESOURCE_MODE_SOURCE_BINDINGS_ONLY" and all(r[k]==v for k,v in last.items()),"entire actual emitted report subset")
 need(len(emissions)==8 and len(r["stages"])==7,"all seven original SOURCE stages")
 need(r["all_inputs_unchanged"]is True and r["all_original_comparison_case_and_budget_files_preserved"]is True,"all original predicates preserved")
 for k in("native_executed","Torch_executed","compiler_executed","cold_started","actual_cold_admission_executed","numerical_qualification_transferred"):need(r[k]is False,"explicit SOURCE only")
 need(r["functions"]==1247 and r["compiler_units"]==25 and r["source_sha256"]=="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6","actual frozen mathematical identity")
 need(r["mathematical_project_sha256"]=="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e" and r["mathematical_contract_sha256"]=="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9","cold mathematical producer remains separate")
 need(r["verifier_project_sha256"]=="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a" and r["verifier_contract_sha256"]=="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99","actual source bridge remains separate")
 expected=dict(F64_cases=1124,F64_sessions=1175,fixed_reference_files=12570,original76=76,original76_suites=[26,32,14,4],original7_resources=7,original_F64_source_cases=87,original_cases=16365,original_files=206,original_groups=35)
 need(r["original_denominators"]==expected,"every original case denominator")
 return r,rraw
def all_names(root):
 return sorted(p.relative_to(root).as_posix()for p in root.rglob("*")if not stat.S_ISDIR(p.lstat().st_mode))
def validate_inventory(row):
 root=Path(row["directory"]);need(all_names(root)==[x["name"]for x in row["files"]],"complete unchanged directory census")
 for f in row["files"]:
  path=root/f["name"];st=path.lstat();kind="regular"if stat.S_ISREG(st.st_mode)else"symlink"if stat.S_ISLNK(st.st_mode)else"other"
  need(kind==f["type"] and stat.S_IMODE(st.st_mode)==f["mode"] and st.st_size==f["bytes"] and st.st_nlink==f["nlink"],"complete original filesystem metadata")
  if kind=="regular"and f["nlink"]==1:need(sha(read(path))==f["sha256"],"all inventoried original bytes")
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated publication only")
 selfraw=read(Path(__file__).resolve(),a.expected_self_sha256);inventory=json.loads(read(I,IPIN));report,report_raw=verify_terminal()
 need(inventory["all_production_files"]==87 and inventory["generation_files"]==56,"all frozen source and preparation files")
 for row in (*inventory["production_directories"].values(),*inventory["evidence_directories"].values()):validate_inventory(row)
 P.mkdir(mode=0o700,exist_ok=False);(P/"payload").mkdir();(P/"parts").mkdir()
 originals=[];contents={};seen=set();payload={};fixtures=[]
 def add(path,name,role):
  need(str(path)not in seen and name not in contents,"unique complete original mapping")
  raw=read(path);seen.add(str(path));contents[name]=raw
  originals.append(dict(path=name,source_path=str(path),role=role,bytes=len(raw),mode=stat.S_IMODE(path.lstat().st_mode),sha256=sha(raw),git_blob_sha1=git(raw)));return raw
 def pub(path,raw,origin=None):
  need(path not in payload,"unique publication path");dest=P/"payload"/path;write(dest,raw)
  payload[path]=dict(path=path,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(dest),original_source=origin)
 for name,row in sorted(inventory["production_directories"].items()):
  root=Path(row["directory"])
  for f in row["files"]:
   need(f["type"]=="regular"and f["nlink"]==1,"all production files regular")
   raw=add(root/f["name"],"production/"+name+"/"+f["name"],"complete_frozen_production_and_preparation")
   need(sha(raw)==f["sha256"]and len(raw)==f["bytes"],"complete original production pin")
   pub((root/f["name"]).relative_to(R).as_posix(),raw,str(root/f["name"]))
 need(len(payload)==87,"56 original derived production plus24 preparation and7 readback correction")
 for name,row in sorted(inventory["evidence_directories"].items()):
  root=Path(row["directory"])
  for f in row["files"]:
   path=root/f["name"]
   if f["type"]!="regular"or f["nlink"]!=1:
    need(name=="exact1247-original35-zero-length-readback-controls-v1"and f["name"]in("fixtures/hard-alias","fixtures/hard-original","fixtures/symlink"),"only three explicit rejected-link fixtures")
    st=path.lstat();item=dict(source_path=str(path),**f)
    if f["type"]=="regular":
     need(f["nlink"]==2 and f["bytes"]==0,"exact original empty hardlink rejection fixture")
     fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
     try:
      fs=os.fstat(fd);raw=os.read(fd,1);need((fs.st_dev,fs.st_ino,fs.st_nlink,fs.st_size)==(st.st_dev,st.st_ino,2,0)and raw==b"","whole empty hardlink bytes")
     finally:os.close(fd)
     item.update(device=st.st_dev,inode=st.st_ino,content_sha256=sha(b""),content_base64="")
    else:
     need(f["type"]=="symlink"and f["nlink"]==1,"exact original symlink refusal fixture")
     target=os.readlink(path);need(len(os.fsencode(target))==f["bytes"],"entire original symlink text")
     item.update(target=target,target_bytes_hex=os.fsencode(target).hex())
    z=path.lstat();need((st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_nlink,st.st_mtime_ns,st.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_nlink,z.st_mtime_ns,z.st_ctime_ns),"unchanged rejected fixture")
    fixtures.append(item);continue
   raw=add(path,"source-output/"+name+"/"+f["name"],"all_complete_source_reports_logs_inverses_and_refusal_data")
   need(sha(raw)==f["sha256"]and len(raw)==f["bytes"],"entire original SOURCE output")
 need(len(fixtures)==3,"all deliberate non-single-link test artifacts explicitly described")
 hard=[x for x in fixtures if x["type"]=="regular"];need(len(hard)==2 and (hard[0]["device"],hard[0]["inode"])==(hard[1]["device"],hard[1]["inode"]),"original hardlink pair relationship")
 dump(P/"link-fixtures-original-metadata.json",dict(schema=SCHEMA+".rejected-link-fixtures",files=fixtures,not_restored_as_files_or_links=True,all_other_original_records_restored_as_regular_single_link=True,original_fixture_builder_included=True))
 add(P/"link-fixtures-original-metadata.json","publication/link-fixtures-original-metadata.json","complete_three_rejected_link_fixture_descriptions")
 paths=[(Path(__file__).resolve(),"publication/packager.py"),(OLD,"publication/original-publication-helpers.py"),(RESTORE,"publication/restore.py"),(DERIV,"publication/restorer-derivation.json"),(I,"publication/complete-input-census.json"),(I.parent/"actual-terminal-and-output.json","publication/actual-census-terminal-and-output.json"),(B/"continuation-inputs/inspect-exact1247-original35-completed-source-v1.py","publication/complete-census-verifier.py")]
 for path,name in paths:add(path,name,"complete_publication_or_census_source")
 for name,pin in(("original35-exact1247-census-failure999e-history-v1.json","7eee99449c7a6590c8e065b10647b0e6245cf08c1802792f1353f8234b7a0934"),("original35-exact1247-numeric-anchor9a21-history-v1.json","50f95aa51733e61be1f9de6051a1f5733171cea1128c3e6f676300802e33d56a"),("original35-exact1247-overlap-anchor9a70-history-v1.json","402ca5ce50ec89ce0fda86b8f7c77b0e902d7e2bef608eb782b11bb2c90ab90c"),("original35-exact1247-namespace-collision9af8-history-v1.json","cc2680ecf4790856e729d1b8cfbfd6963e68ec9788bdb312dec076a8f93a5d49")):
  read(B/"continuation-inputs"/name,pin);add(B/"continuation-inputs"/name,"preparation-history/"+name,"complete_preserved_failed_preparation_history")
 deriv=json.loads(read(DERIV,DPIN));rest=read(RESTORE,RPIN).decode()
 for e in reversed(deriv["edits"]):
  need(rest.count(e["after"])==e["count"]==1,"complete original restorer inverse");rest=rest.replace(e["after"],e["before"])
 need(rest==deriv["whole_original_restorer"]and sha(rest.encode())==deriv["original_sha256"],"every path type mode SHA and EOF predicate unchanged")
 dump(P/"complete-source-input-identities.json",dict(schema=SCHEMA+".source-identities",source_report_sha256=sha(report_raw),master_direct_inputs=report["source_inputs"],all_master_direct_inputs_unchanged=report["all_inputs_unchanged"],fresh_source_callback_report_path=str(DONE/"source-callback/report.json"),fresh_source_callback_report_sha256=sha(read(DONE/"source-callback/report.json")),physical_transitive_inputs_not_archived=True))
 add(P/"complete-source-input-identities.json","publication/complete-source-input-identities.json","complete_actual_master_input_identity_map")
 originals.sort(key=lambda x:x["path"]);need(len(originals)<1000 and sum(x["bytes"]for x in originals)<50000000,"bounded complete SOURCE-only increment")
 catalog=dict(schema=SCHEMA,files_count=len(originals),original_bytes=sum(x["bytes"]for x in originals),files=originals,production_files=87,original_derived_production_files=56,preparation_history_framework_files=24,zero_length_readback_framework_files=7,production_directory_census=inventory["production_directories"],all_source_output_censuses=inventory["evidence_directories"],physical_source_inputs_listed=dict(master_direct=len(report["source_inputs"])),physical_source_inputs_archive_included=False,native_qualification_transferred=False,source_sha256=report["source_sha256"],functions=1247,actual_source_job_id="1a265f1afe9-10ced-9bb8",explicit_nonregular_test_fixture_descriptions=3,common_bridge_completion_git_commit="130a3371311277e121e44b547921d2dfe91e1fcb")
 catraw=enc(catalog);write(P/"originals-manifest.json",catraw);stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT)as archive:
  for row in originals+[dict(path="MANIFEST.json",mode=0o600,bytes=len(catraw))]:
   raw=catraw if row["path"]=="MANIFEST.json"else contents[row["path"]]
   member=tarfile.TarInfo(row["path"]);member.size=len(raw);member.mode=row["mode"];member.uid=member.gid=0;member.uname=member.gname="";member.mtime=0;archive.addfile(member,io.BytesIO(raw))
 tarraw=stream.getvalue();compressed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6);parts=[]
 for number,at in enumerate(range(0,len(compressed),9000000)):
  raw=compressed[at:at+9000000];name="parts/complete-source-records.tar.xz.part"+str(number).zfill(4);write(P/name,raw);parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema=SCHEMA+".archive-index",catalog_sha256=sha(catraw),archive_bytes=len(compressed),archive_sha256=sha(compressed),tar_bytes=len(tarraw),tar_sha256=sha(tarraw),parts=parts)
 dump(P/"parts-index.json",index);write(P/"restore.py",read(RESTORE,RPIN))
 argv=[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--catalog",str(P/"originals-manifest.json"),"--expected-catalog-sha256",sha(catraw),"--index",str(P/"parts-index.json"),"--expected-index-sha256",sha(enc(index)),"--output",str(P/"recovered"),"--report",str(P/"roundtrip-report.json")]
 start=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=300);write(P/"restore.stdout",r.stdout);write(P/"restore.stderr",r.stderr)
 dump(P/"restore-process.json",dict(argv=argv,exit_code=r.returncode,seconds=time.monotonic()-start,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),stdout_EOF=True,stderr_EOF=True));need(r.returncode==0 and not r.stderr,"actual complete restore")
 for row in originals:need(read(P/"recovered"/row["path"],row["sha256"])==read(Path(row["source_path"]),row["sha256"])and stat.S_IMODE((P/"recovered"/row["path"]).lstat().st_mode)==row["mode"],"every restored original byte and mode equals unchanged source")
 for row in (*inventory["production_directories"].values(),*inventory["evidence_directories"].values()):validate_inventory(row)
 for name in("report.json","authoritative-terminal.json","authoritative-output.json","actual-terminal-and-output.json"):
  pub(E+"/actual-source/"+name,read(DONE/name),str(DONE/name))
 for sub in("dtype","execution","explicit-mode","inverses","resource-reader","resource","source-callback"):
  pub(E+"/actual-source/"+sub+"-report.json",read(DONE/sub/"report.json"),str(DONE/sub/"report.json"))
 for key in("exact1247-original35-source-derivation-v6","exact1247-original35-source-controls-v6","exact1247-original35-zero-length-readback-controls-v1","exact1247-original76-preparation-source-controls-v2"):
  root=B/key;name="failure.json"if key=="exact1247-original35-source-controls-v6"else"report.json"
  pub(E+"/history/"+key+"/"+name,read(root/name),str(root/name))
 for name in("originals-manifest.json","parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr","link-fixtures-original-metadata.json","complete-source-input-identities.json"):pub(E+"/"+name,read(P/name),str(P/name))
 for path,name in((Path(__file__).resolve(),"packager.py"),(DERIV,"restorer-derivation.json"),(OLD,"original-publication-helpers.py")):pub(E+"/"+name,read(path),str(path))
 for part in parts:pub(E+"/"+part["path"],read(P/part["path"],part["sha256"]),str(P/part["path"]))
 note="""# Exact1247 original35, original76, F64 and resource SOURCE bindings

This increment publishes the complete 56 adapted production files, 24 preparation and full-inverse history files, and seven files of the independent zero-length input readback correction. All nine directories are copied in full without changing their frozen source contracts.

Actual job 1a265f1afe9-10ced-9bb8 completed all seven SOURCE stages: the entire 56-file inverse, a fresh 1247-to-original800 source callback, 120 dtype source refusals, 94 resource source refusals, 96 resource-reader refusals, 33 mode refusals, and 97 execution source refusals. The independent original76 source gate also passed its original nine refusals and full observer/reader inverse. The original 35 groups / 16,365 cases, all 76 cases, 206 original files and 12,570 unique physical reference inputs, F64 1,124 cases / 1,175 sessions and 87 original source cases, seven resource roles, all numerical and complete Owner predicates, and original 45,000 / 9,000 second budgets remain unchanged.

The mathematical cold producer remains project0b5622b9 / contract44726b82, source241f48b0 and 1,247 functions. The explicit source verifier remains bridge project7eef8e43 / contract03386b40. These identities are separate. Compiler-unit evidence refers to the actual 25 units from completed source recovery9794; no unit count or ELF is inferred for later native admission.

The archive includes every declared regular file from all five source-result and preparation directories, all 56 original predecessor files, the original H terminal and full stdout/stderr bytes, full reports and source-input identity maps, all refusal-data streams, old failed preparations and the zero-length failure, the explicit correction, and the complete package/restorer sources. All declared records are restored and compared byte for byte and mode for mode to unchanged live originals. Three deliberate link-type rejection fixtures are preserved as complete metadata/target/empty-content descriptions; they are explicitly not restored as links or represented as ordinary source files. The original fixture-generating checker is included.

The actual failure9b77 rejected three legitimate empty stderr inputs. The new independent readback layer checks exact captured byte length, full SHA, and regular single-link type; its empty/nonempty positives, eight refusal controls, and full original checker inverse passed before9bb8. The failed layer and original reports remain intact.

This is source preparation only. No original35, original76, F64, seven-resource, native numerical, cold-build or default-runtime result is transferred. Complete transitive source-input identity maps and fresh source proof reports are preserved, but this package does not copy all transitive physical source contents. Later execution must admit the one actual cold pair and complete ELF bytes independently.
"""
 pub(E+"/README.md",note.encode());rows=[payload[k]for k in sorted(payload)];entries=[];inline=[];binary=[];binary_names={E+"/"+x["path"]for x in parts}
 for row in rows:
  raw=read(Path(row["physical_path"]),row["sha256"]);e=dict(path=row["path"],mode=row["mode"],type="blob")
  if row["path"]in binary_names:e["sha"]=row["git_blob_sha1"];binary.append(e)
  else:e["content"]=raw.decode("utf-8");inline.append(e)
  entries.append(e)
 manifest=dict(schema=SCHEMA+".publication",files=rows,files_count=len(rows),production_files=87,actual_source_job_id="1a265f1afe9-10ced-9bb8",source_inputs_listed=catalog["physical_source_inputs_listed"],archive=dict(originals=len(originals),original_bytes=catalog["original_bytes"],bytes=len(compressed),sha256=sha(compressed),catalog_sha256=sha(catraw)),physical_source_inputs_archive_included=False,native_qualification_transferred=False)
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 final=dict(status="PASS_COMPLETE_ORIGINAL35_SOURCE_PUBLICATION_ONLY",production_files=87,original_derived_files=56,preparation_files=24,readback_correction_files=7,publication_files=len(rows),inline_files=len(inline),binary_files=len(binary),complete_original_files=len(originals),complete_original_bytes=catalog["original_bytes"],explicit_rejected_link_fixture_descriptions=3,archive_bytes=len(compressed),archive_sha256=sha(compressed),catalog_sha256=sha(catraw),parts_index_sha256=sha(enc(index)),publication_manifest_bytes=len(enc(manifest)),publication_manifest_sha256=sha(enc(manifest)),tree_entries_bytes=len(enc(entries)),tree_entries_sha256=sha(enc(entries)),all_originals_restored_and_live_bytes_modes_equal=True,all_production_censuses_unchanged=True,native_executed=False,Torch_executed=False,source_rerun=False,cold_started=False)
 dump(P/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);a=p.parse_args()
 try:main(a)
 except BaseException as e:
  if P.is_dir()and not(P/"failure.json").exists():dump(P/"failure.json",dict(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),native_executed=False,source_rerun=False))
  raise

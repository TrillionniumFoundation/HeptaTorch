#!/usr/bin/env python3
"""Publish Neg production and a compact exact source/failed-trial checkpoint first."""
import base64,hashlib,importlib.util,io,json,lzma,os,stat,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=B/"negative-f32-layout-draft-v1";Q=B/"targeted-grad-native-draft-v1";O=D/"production-source-preflight-v1";P=T/"negative_f32_preserve_format_v1"
PUB=B/"publication-negative-f32-source-compact-v1";PREFIX=Path("evidence/negative-f32-preserve-format-source-20261210")
FULL=B/"continuation-inputs/package-negative-source-and-targeted-model-complete-v1.py"
RESTORER=B/"continuation-inputs/restore-negative-targeted-complete-evidence-v1.py"
def load(path,name):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
f=load(FULL,"negative_compact_complete_source_packaging_helpers");read=f.read;need=f.need;save=f.save;write=f.write;summary=f.summary;sha=f.sha;allfiles=f.allfiles
def main():
 PUB.mkdir(exist_ok=False);payload=PUB/"payload";evidence=payload/PREFIX;started=time.monotonic()
 try:
  need(sha(read(FULL))=="4750622d25933b356a80761617f1fa70485e7db3c3b52f96a73d2b2d77fbfc16","whole complete source packager used only for file helpers")
  installed=json.loads(read(O/"installation.json"));need(installed["source_sha256"]==f.SOURCE_SHA and installed["files"]==29,"actual29 production installation")
  control=json.loads(read(O/"source-controls/report.json"));need(control["variants"]==18 and control["production_refusals"]==36 and control["framework_corruption_refusals"]==18,"all actual local source and framework rejections")
  compiler=json.loads(read(O/"compiler-preflight/report.json"));need(compiler["functions"]==1221 and compiler["units"]==24 and len(compiler["processes"])==24 and all(row["exit_code"]==0 and row["stderr_bytes"]==0 for row in compiler["processes"]),"all24 fixed physical compiler units")
  need(compiler["linker_executed"]is False and compiler["native_runtime_executed"]is False,"preflight only")
  checkpoint=read(D/"source-only-review-checkpoint-v1.json","d11ed9ca4dd9a6e248b491cc65e1e5698832b1710213b8d3760bcaaca1b8e731")
  paths=set(allfiles(P))|{Path(__file__).resolve(),FULL,RESTORER,D/"source-only-review-checkpoint-v1.json",D/"final-models-authoritative-raw-v1.json",D/"complete-initial-jobs-authoritative-raw-v2.json",O/"installation.json",O/"production-manifest.json",O/"aggregate.hepta"}
  paths|=set(allfiles(O/"source-controls"))|set(allfiles(O/"compiler-preflight"))
  for name in("source-controls","all-original-physical-compiler-units"):
   for suffix in(".stdout",".stderr",".process.json"):paths.add(O/"logs"/(name+suffix))
  source_origin=json.loads(read(P/"source-origin.json"))
  for row in source_origin["complete_inputs"]:
   raw=read(Path(row["path"]),row["sha256"]);need(len(raw)==row["bytes"],"whole local source origin");paths.add(Path(row["path"]))
  for root in(D,Q):
   for path in root.glob("*.json"):paths.add(path)
   for path in root.glob("*/report.json"):
    if path.parent!=O:paths.add(path)
   for failure in root.rglob("failure.json"):
    if O in failure.parents:continue
    paths|=set(allfiles(failure.parent))
  for reference in(D/"reference-v1",Q/"reference-study-v1"):
   paths|={p for p in reference.iterdir()if p.is_file()}
   report=json.loads(read(reference/"report.json"))
   for name,row in report["source_inputs"].items():
    raw=read(Path(name),row["sha256"]);need(len(raw)==row["bytes"],"whole original reference observer source");paths.add(Path(name))
  for root in(D/"source-v1",D/"source-v2",Q/"source-v1",D/"non-f32-reserve-source-inspection-v1"):paths|=set(allfiles(root))
  for path in(B/"continuation-inputs").glob("*"):
   if path.is_file()and path.suffix in(".py",".json")and any(token in path.name for token in("targeted-grad","negative-f32","negative-targeted","negative-and-targeted")):paths.add(path)
  rows=[];objects={}
  for path in sorted(paths):
   raw=read(path);row=dict(source_path=str(path),restore_path="originals/"+str(path).lstrip("/"),mode=stat.S_IMODE(path.stat().st_mode),**summary(raw));rows.append(row)
   old=objects.setdefault(row["sha256"],dict(path=str(path),bytes=len(raw)));need(old["bytes"]==len(raw),"one complete object")
  catalog=dict(schema="heptatorch.lossless-complete-members.v1",members=rows,selection="all production/local source-origin files, complete parent/inverses, all located failure directories, fixed observation files and complete current source/compiled-unit checkpoint; successful per-case trials deferred to subsequent full archive")
  catalog_raw=save(PUB/"complete-members.json",catalog)
  tarpath=PUB/"complete-source-checkpoint.tar"
  with tarfile.open(tarpath,"w",format=tarfile.USTAR_FORMAT)as out:
   def member(name,raw):
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;out.addfile(info,io.BytesIO(raw))
   member("complete-members.json",catalog_raw)
   for pin,row in sorted(objects.items()):member("cas/"+pin,read(Path(row["path"]),pin))
  archive=PUB/"complete-source-checkpoint.tar.xz"
  with tarpath.open("rb")as inp,lzma.open(archive,"xb",preset=6,check=lzma.CHECK_CRC64)as out:
   while raw:=inp.read(1024*1024):out.write(raw)
  whole=read(archive);parts=[]
  for ordinal,offset in enumerate(range(0,len(whole),9000000)):
   raw=whole[offset:offset+9000000];name="archive/source-checkpoint.tar.xz.part-"+str(ordinal).zfill(4);write(evidence/name,raw);parts.append(dict(ordinal=ordinal,file=name,**summary(raw)))
  index=dict(schema="heptatorch.lossless-cas-package.v1",members=len(rows),original_bytes=sum(r["bytes"]for r in rows),cas_objects=len(objects),cas_bytes=sum(r["bytes"]for r in objects.values()),path_identity_preserved=True,regular_single_link_restore_required=True,catalog=summary(catalog_raw),container=summary(whole),uncompressed_tar_bytes=tarpath.stat().st_size,parts=parts)
  save(evidence/"archive-index.json",index);write(evidence/"restore.py",read(RESTORER,"239bc01d2e71f3649368399432aed5eb4e3a800d0793ff6b452efc4cb277484b"))
  restore=load(evidence/"restore.py","negative_compact_original_restorer");destination=PUB/"roundtrip";roundtrip=restore.restore(evidence,destination)
  for row in rows:
   old=read(Path(row["source_path"]),row["sha256"]);new=read(destination/row["restore_path"],row["sha256"]);need(old==new and len(new)==row["bytes"]and stat.S_IMODE((destination/row["restore_path"]).stat().st_mode)==row["mode"],"all selected originals exact bytes/modes roundtrip")
  roundtrip["all_original_bytes_and_modes_independently_compared"]=True;save(evidence/"roundtrip-report.json",roundtrip)
  negative=json.loads(read(D/"entry-model-v3-exact-public-gradient-fixture/report.json","44928ad7a86a596a87db48bb075c184dd5c39c87271be50e3e4376223d293876"))
  need(len(negative["cases"])==290 and not negative["failures"]and negative["actual_successful_rounds"]==870,"original all290/870 actual Neg model")
  read(Q/"entry-model-v6-negative-marker-census/report.json","bfe3dc49c2b4a6bb1ddb987d7d526721cad11b743487dbd6bfb5dad3d93799d4")
  read(P/"project.py",f.PROJECT_SHA);read(P/"source-contract.json",f.CONTRACT_SHA)
  production=list(sorted(allfiles(P)));need(len(production)==29,"29 entire frozen production files")
  for path in production:write(payload/path.relative_to(R),read(path))
  copied=[
   (O/"installation.json","reports/installation.json"),(O/"production-manifest.json","reports/production-manifest.json"),
   (O/"source-controls/report.json","reports/source-controls.json"),
   (D/"source-only-review-checkpoint-v1.json","reports/source-authoritative-checkpoint-raw.json"),
   (D/"final-models-authoritative-raw-v1.json","reports/final-models-authoritative-raw.json"),
   (D/"complete-initial-jobs-authoritative-raw-v2.json","reports/initial-jobs-authoritative-raw.json"),
   (D/"entry-model-v3-exact-public-gradient-fixture/report.json","reports/negative-290-model.json"),
   (Q/"entry-model-v6-negative-marker-census/report.json","reports/targeted-250-model.json"),
   (D/"reference-v1/report.json","reports/negative-fixed-reference.json"),
   (Q/"reference-study-v1/report.json","reports/targeted-fixed-reference.json"),
   (D/"model-v3-exact-public-gradient-fixture-derivation.json","reports/empty-fixture-entire-inverse.json"),
   (D/"non-f32-reserve-source-inspection-v1/report.json","reports/non-f32-source-inspection.json"),
   (Path(__file__).resolve(),"source/package-source-checkpoint.py")]
  for source_path,name in copied:write(evidence/name,read(source_path))
  compiler_summary={k:compiler[k]for k in("status","source_sha256","functions","blocks","units","compiler_sha256","processes","all_block_parameters_and_instruction_definitions_unique","linker_executed","native_runtime_executed","objects_reused_by_cold_build","numerical_qualification_transferred")}
  compiler_summary["complete_report"]=dict(source_path=str(O/"compiler-preflight/report.json"),**summary(read(O/"compiler-preflight/report.json")))
  compiler_summary["complete_report_recoverable_from_archive"]=True;save(evidence/"reports/compiler-stage-summary.json",compiler_summary)
  scope=dict(schema="heptatorch.negative-source-checkpoint.scope.v1",source_sha256=f.SOURCE_SHA,project_sha256=f.PROJECT_SHA,contract_sha256=f.CONTRACT_SHA,
   parent_source_sha256="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084",production_files=29,functions=1221,
   changed_functions=["unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets"],
   added_functions=["negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout"],
   unchanged_parent_functions=1214,whole_parent_inverse=True,local_source_variants=18,local_production_refusals=36,framework_corruption_refusals=18,actual_compiler_units=24,
   whole800_source_seal_at_preserved_checkpoint="RUNNING_NOT_QUALIFIED_BY_THIS_PACKAGE",source_pipeline_job="1a26541a28c-10ced-93aa",
   negative_model=dict(cases=290,rounds=870,forward_words=6976,direct_gradient_words=20928,failures=0,not_directly_observed_reference_fields=negative["not_directly_observed_reference_fields"]),
   targeted_model=dict(cases=250,rounds=1000,numerical_equivalents=457,matched_original_Saved_exceptions=143,explicit_unsupported_rejections=400,unexpected_failures=0),
   targeted_prototype_included_in_production=False,model_aggregate_functions=1251,model_aggregate_source_sha256="ea34c83e869a5899633a01a54719a6e38a6d7e16e6cf2c0d120f7c4d6d6b6f72",
   source_model_not_native_qualification=True,native_execution_performed=False,new_cold_build_started=False,OS_transaction_rollback_claimed=False,
   marker_non_F32_reachable_gradient_domain_status="UNDER_SOURCE_INVESTIGATION_NOT_QUALIFIED",
   exact_selected_archive_members=len(rows),exact_selected_archive_bytes=index["original_bytes"],full_214947_member_archive_in_this_increment=False,
   all_successful_per_case_physical_trials_in_this_increment=False,all_located_failure_directories_included=True,complete_selected_archive_roundtrip=True,Git_blob_uploads_not_claimed_by_packager=True)
  save(evidence/"SCOPE.json",scope)
  readme="""# F32 Neg preserve-format: production source and exact evidence checkpoint

The 29 production files repair F32 Neg forward and incoming-gradient layout and reserve graph6 backward storage before execution. Three changed bodies and four new bodies recover the exact common1217 parent; its other 1,214 bodies are unchanged. This package preserves the full original and changed functions, aliases, complete source/reference inventories, execution framework originals and exact inverses.

## Actual completed checks

The unchanged generic parser, whole-function SSA and call ABI accepted the 1,221-function source. All 18 full-source mutations caused both production guards to reject them (36 rejections); 18 additional complete original/projected framework corruptions were rejected. Each of 24 declared physical compiler units actually returned zero and produced a validated x86-64 relocatable object. There was no linker, cold build or native runtime execution.

The unique source job 1a26541a28c-10ced-93aa was still performing its complete canonical800 source seal at the preserved raw checkpoint. This increment claims only the already-completed parent inverse, source controls and compiler stages. A later terminal evidence increment will carry the actual whole800 outcome.

The independent Neg model preserves all 290 fixed-reference cases and 870 gradient rounds: 6,976 forward words and 20,928 gradient words, exact zero signs/NaN payload words, full physical Storage bytes and extent, layout/offset, Version, aliases and protected existing public gradients. All 290/870 passed. Python is_leaf, is_view and base_is_none are not directly observed.

The separate bounded wire142 prototype preserves 250 cases and 1,000 rounds: 457 numerical-equivalence rounds, 143 matching original Saved-exception rounds, and 400 explicitly unsupported-domain rejections. The 400 are not numerical passes. Wire142 is not included in this standalone Neg component. Its larger interpreted aggregate has 1,251 functions and requires separate future integration and qualification.

References use the original fixed oracle, eleven provenance checks and 12,567 installed-file checks before and after. Original HIA integer and memory instructions are interpreted without Torch or host-libm arithmetic replacements. Models do not establish machine-code behavior, OS transaction rollback or native resource recovery.

## Preserved failures and current boundary

Initial targeted-study layout failures, missing graph6 reserve failures, and the wrong empty existing-gradient fixture remain with their original source/reports and complete located failure directories. The final fixture correction reconstructs exactly the original recorded physical bytes, including zero-byte Storage; it changes no reference, comparison or denominator. Its whole-file inverse is included.

The graph6 marker preserves every old graph82/83 predicate and has no new dtype filter. Non-F32 Neg dispatch and the reachable gradient domain remain under source investigation; this F32 matrix is not all-dtype qualification.

## Exact recovery and deferred bulk evidence

archive-index.json binds the exact selected catalog, ordered compressed parts, SHA256 and Git blob SHA1. restore.py rejects extra, missing, escaping and linked archive members and restores each original path into an independent regular single-link file with its original mode. The roundtrip report compares every selected restored file against its unchanged original.

This increment includes all 29 production files, complete source-origin inputs and parent inverses, fixed observation files and observer sources, every located failure directory, and completed compiler/control artifacts. The much larger successful per-case physical trial closure is retained on the host for a separate lossless archive increment. It is not claimed to be present in this Git increment. Complete reports remain intact; summaries do not substitute for deferred raw-trial publication.

Upstream source copyrights and notices remain in their complete original files. SCOPE.json and the archive catalog define the precise included paths and qualification boundaries.
"""
  write(evidence/"README.md",readme.encode())
  leaves=[];entries=[];blobs=[]
  for path in sorted(allfiles(payload)):
   raw=read(path);relative=str(path.relative_to(payload));row=dict(path=relative,mode="100644",type="blob",**summary(raw));leaves.append(row)
   try:text=raw.decode("utf-8");need(text.encode()==raw,"exact original UTF8")
   except UnicodeDecodeError:text=None
   if text is not None and len(raw)<=60000:entries.append(dict(path=relative,mode="100644",type="blob",content=text))
   else:
    entries.append(dict(path=relative,mode="100644",type="blob",sha=f.git(raw)));blobs.append(dict(ordinal=len(blobs),source=str(path),**row))
  manifest=dict(schema="heptatorch.complete-publication-manifest.v1",scope="frozen source, exact parent inverse, actual compiler and model checkpoint only",production_files=29,files=leaves,selected_original_members=len(rows),selected_original_bytes=index["original_bytes"],full_raw_archive_deferred=True)
  manifest_raw=save(PUB/"manifest.json",manifest);entry_raw=save(PUB/"tree-entries.json",entries);blob_raw=save(PUB/"blob-entries.json",blobs)
  metadata=PUB/"metadata-transport";metadata.mkdir();chunks=[]
  for ordinal,offset in enumerate(range(0,len(entry_raw),45000)):
   raw=entry_raw[offset:offset+45000];text=base64.b64encode(raw);name="chunk-"+str(ordinal).zfill(4)+".txt";write(metadata/name,text)
   chunks.append(dict(file=name,offset=offset,raw_bytes=len(raw),raw_sha256=sha(raw),base64_bytes=len(text),base64_sha256=sha(text)))
  save(metadata/"index.json",dict(bytes=len(entry_raw),sha256=sha(entry_raw),chunks=chunks))
  result=dict(status="PASS_COMPLETE_SOURCE_CHECKPOINT_PACKAGE_AND_ALL_SELECTED_BYTES_ROUNDTRIP_ONLY",payload_files=len(leaves),production_files=29,blob_required=len(blobs),
   source_sha256=f.SOURCE_SHA,source_project_sha256=f.PROJECT_SHA,source_contract_sha256=f.CONTRACT_SHA,selected_members=len(rows),selected_original_bytes=index["original_bytes"],
   cas_objects=len(objects),cas_bytes=index["cas_bytes"],archive_parts=len(parts),archive_bytes=len(whole),archive_sha256=sha(whole),catalog_sha256=sha(catalog_raw),
   manifest_sha256=sha(manifest_raw),tree_entries_sha256=sha(entry_raw),blob_entries_sha256=sha(blob_raw),roundtrip_report_sha256=sha(read(evidence/"roundtrip-report.json")),
   seconds=time.monotonic()-started,whole800_source_stage_not_claimed=True,native_execution=False,cold_started=False,Git_tree_or_ref_updated=False)
  save(PUB/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(PUB/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),native_executed=False,Git_tree_or_ref_updated=False));raise
if __name__=="__main__":main()

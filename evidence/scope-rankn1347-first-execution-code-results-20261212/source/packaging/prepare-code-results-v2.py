#!/usr/bin/env python3
"""Complete code/small-results successor; does not rerun packaging or any qualification."""
from pathlib import Path
import importlib.util,json,hashlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
F=C/"package-scope-rankn147-first-execution-v1.py"
assert hashlib.sha256(F.read_bytes()).hexdigest()=="d2f594e98a4b45c8fa0771be04917e02a3bac0c5f726f23217a16a3a3e345860"
spec=importlib.util.spec_from_file_location("frozen_rankn_package",F);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def main():
 O=m.PUB/"code-results-increment-v2";P=O/"payload";E=P/m.CPREFIX
 m.need(not O.exists(),"fresh successor only")
 manifest=json.loads(m.stable(m.PUB/"manifest.json")[0]);h=json.loads(m.stable(m.HANDOFF)[0]);selected=[];omitted=[]
 for row in manifest["leaves"]:
  path=row["path"]
  take=path.startswith("tools/")or(not row["blob_required"]and not path.startswith(m.PREFIX+"/archive/")and path not in(m.PREFIX+"/README.md",m.PREFIX+"/restore.py"))
  if not take:omitted.append(row);continue
  target=path if path.startswith("tools/")else m.CPREFIX+"/"+path[len(m.PREFIX)+1:]
  raw,mode=m.stable(row["physical_path"]);m.need(len(raw)==row["bytes"]and m.sha(raw)==row["sha256"]and m.git(raw)==row["git_blob_sha1"],"frozen complete payload")
  m.write(P/target,raw,mode);selected.append(dict(original_path=path,path=target,bytes=len(raw),sha256=m.sha(raw),git_blob_sha1=m.git(raw),mode=row["mode"]))
 # Exact production census across all three qualifier and both reference source directories.
 expected={}
 for root in h["production_directories"]+h["reference_source_directories"]:
  for src in Path(root).rglob("*"):
   if src.is_file():expected[str(src.relative_to(m.R))]=m.describe(src)
 actual={str(p.relative_to(P)):m.describe(p)for p in(P/"tools/current_runtime").rglob("*")if p.is_file()}
 m.need(set(actual)==set(expected),"all complete production/reference files")
 for path,row in expected.items():
  a=actual[path];m.need(all(a[k]==row[k]for k in("bytes","sha256","git_blob_sha1","mode")),"full source bytes and mode")
 m.copy(m.PUB/"actual-authority-raw-v1.json",E/"packaging/actual-authority-raw-v1.json")
 m.copy(Path(__file__),E/"source/packaging/prepare-code-results-v2.py")
 corrected=dict(original_increment_report=m.describe(m.PUB/"code-results-increment-v1/report.json"),
  original_omitted_source="tools/current_runtime/tensor_rankn_geometry_core_qualification_v1/framework-derivation.json",
  full_source_bytes=98903,full_source_sha256="df70676def49e6e79a7da76f94087857170f6df8a1dbc350c2285ca8d84d2db6",
  cause="Generic >60000-byte blob selection omitted this original JSON source from the first code-only subset. Full126-leaf archive and restore never omitted it.",
  original_files_untouched=True,source_or_numerical_gate_rerun=False)
 m.write(E/"code-increment-v1-scope-correction.json",m.js(corrected))
 scope=dict(status="PASS_COMPLETE_38_PRODUCTION_REFERENCE_FILES_AND_SMALL_RESULTS_INCREMENT_ONLY",production_reference_files=len(expected),
  full_packet_manifest=m.describe(m.PUB/"manifest.json"),actual_package_authority=m.describe(m.PUB/"actual-authority-raw-v1.json"),
  candidate=h["candidate"],native_frame_counts=h["native_frame_counts"],model_only_scope=h["model_scope"],outside_scope=h["still_pending_outside_this_packet"],
  selected_original_leaves=selected,omitted_raw_catalog_archive_leaves=[dict(path=r["path"],bytes=r["bytes"],sha256=r["sha256"],git_blob_sha1=r["git_blob_sha1"])for r in omitted],
  full_remote_restore_already_verified=True,raw_archive_and_catalog_in_this_increment=False,full_original_files_claimed_published=False,
  prior_increment_incomplete_for_one_framework_derivation=True,all_original_source_bytes_and_modes_unchanged=True,executed_any_qualification_gate=False,Git_commit_or_ref_updated=False)
 m.write(E/"increment-scope.json",m.js(scope))
 m.write(E/"README.md",b"# Rank-N1347 complete code and small results\n\nThis successor includes all38 complete producer, pure-reader and reference source files, including the98903-byte framework inverse, with original bytes and modes. It preserves complete small result files and raw authority text. The first subset's omission is explicitly recorded and its original files remain unchanged.\n\nThe9 archive volumes and compressed full member catalog are excluded and remain pending publication. The full remote archive has actually restored all35665 originals and1510838536 bytes, but this increment does not claim those raw originals are in Git. Core1998/alias2268/protocol115 native and pure evidence remains distinct from HIA-only Owner33. No gates were rerun and no default-runtime or full upstream-contract promotion is claimed.\n")
 leaves,tree,binary=m.git_leaves(P)
 for row,entry in zip(leaves,tree):
  if row["blob_required"]:
   raw,_=m.stable(row["physical_path"]);text=raw.decode("utf-8");m.need(len(raw)<=200000,"bounded complete inline source")
   row["blob_required"]=False;entry.pop("sha");entry["content"]=text
 binary=[]
 output=dict(schema="heptatorch.complete-publication-leaves.v1",prefix=m.CPREFIX,leaves=leaves,entries=len(leaves),payload_bytes=sum(r["bytes"]for r in leaves),binary_entries=0,report=scope)
 m.emit_metadata(O,output,tree,binary)
 report=dict(status=scope["status"],production_reference_files=len(expected),entries=len(leaves),payload_bytes=output["payload_bytes"],maximum_inline_bytes=max(r["bytes"]for r in leaves),
  manifest=m.describe(O/"manifest.json"),tree_entries=m.describe(O/"tree-entries.json"),metadata_transport=m.describe(O/"metadata-zlib-transport-v1/report.json"),no_pending_binary_objects=True,
  raw_archive_in_this_increment=False,full_packet_unchanged=True,all_source_bytes_modes_unchanged=True,qualification_reexecuted=False)
 m.write(O/"report.json",m.js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

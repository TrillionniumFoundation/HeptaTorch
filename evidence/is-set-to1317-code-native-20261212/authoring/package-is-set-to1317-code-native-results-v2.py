#!/usr/bin/env python3
"""Package complete 146 verification code and small actual results; raw corpus stays explicit pending."""
from pathlib import Path
import hashlib,json,os,shutil,stat,tarfile,zlib,base64
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs";D=B/"is-set-to1317-draft-v1";O=B/"publication-is-set-to1317-code-native-results-v1";P=O/"payload"
E="evidence/is-set-to1317-code-native-20261212"
def sha(b):return hashlib.sha256(b).hexdigest()
def gitsha(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,h=None):
 a=p.lstat();raw=p.read_bytes();z=p.lstat();need(p.is_absolute()and p.resolve()==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and(a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_nlink,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(raw)==a.st_size and(h is None or sha(raw)==h),"complete stable original "+str(p));return raw,a
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode)
def main():
 O.mkdir(exist_ok=False);P.mkdir();members={};originals=[]
 def add_raw(rel,raw,source=None,original_mode=None):
  need(rel not in members and not Path(rel).is_absolute()and".."not in Path(rel).parts,"unique normalized publication path")
  raw.decode("utf8","strict");write(P/rel,raw)
  row=dict(path=rel,mode="100644",bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw),source_path=str(source)if source is not None else None,source_mode=original_mode)
  members[rel]=row;return row
 def add(p,rel):
  raw,st=read(p);originals.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(st.st_mode)));return add_raw(rel,raw,p,stat.S_IMODE(st.st_mode))
 add(Path(__file__).resolve(),E+"/authoring/"+Path(__file__).name)
 production=[]
 for name,expected in (("tensor_is_set_to_v1",13),("tensor_is_set_to_size_boundary_v1",6)):
  q=T/name;files=sorted(p for p in q.rglob("*")if p.is_file());need(len(files)==expected and not any("__pycache__"in p.parts for p in files),"all complete frozen production files")
  for p in files:production.append(add(p,"tools/current_runtime/"+name+"/"+str(p.relative_to(q))))
 # Every authoring, controlled inverse and launcher prerequisite is retained as code.
 scripts=["prepare-is-set-to1317-fixed-reference-v1.py","prepare-is-set-to1317-size-reference-v1.py","prepare-is-set-to1317-native-model-pure-source-v1.py","is-set-to1317-qualification-source-v1-payload.json","review-is-set-to1317-independent-source-v1.py","is-set-to1317-native-v1-interpreter-rejection-actual-authority.json"]
 for name in scripts:add(C/name,E+"/authoring/"+name)
 source=B/"is-set-to1317-qualification-source-v1"
 for p in sorted(source.rglob("*")):
  if p.is_file():add(p,E+"/qualification-source/"+str(p.relative_to(source)))
 for label,path in (("reference-preparation",B/"is-set-to1317-reference-preparation-v1"),("size-reference-preparation",B/"is-set-to1317-size-reference-preparation-v1")):
  for p in sorted(path.rglob("*")):
   if p.is_file():add(p,E+"/"+label+"/"+str(p.relative_to(path)))
 review=B/"scope-is-set-to1317-independent-source-review-v1"
 for p in sorted(review.rglob("*")):
  if p.is_file():add(p,E+"/independent-source-review/"+str(p.relative_to(review)))
 critical={}
 for label,path,names in [
 ("reference-main",D/"reference-v1",["report.json","actual-authority-raw-v1.json"]),
 ("reference-size",D/"size-reference-v1",["report.json","actual-authority-raw-v1.json"]),
 ("model-system-python-v1",D/"predicate-model-v1",["report.json","actual-authority-raw-v1.json","semantic-controls.json","input-inventory.json","admission.json"]),
 ("model-fixed-python-v2",D/"predicate-model-v2",["report.json","actual-authority-raw-v1.json","semantic-controls.json","input-inventory.json","admission.json"]),
 ("native",D/"native-qualification-v2",["report.json","actual-authority-raw-v1.json","authoritative-terminal.json","authoritative-output.json","admission.json","input-inventory.json"]),
 ("pure",D/"pure-readback-v1",["report.json","actual-authority-raw-v1.json","admission.json"])]:
  for name in names:critical[label+"/"+name]=add(path/name,E+"/"+label+"/"+name)
 for label in ("predicate-model-v1","predicate-model-v2"):
  for sub in ("actual-bodies","semantic-controls"):
   for p in sorted((D/label/sub).rglob("*")):
    if p.is_file():add(p,E+"/"+label+"/"+sub+"/"+p.name)
 native=json.loads(read(D/"native-qualification-v2/report.json")[0]);pure=json.loads(read(D/"pure-readback-v1/report.json")[0]);model=json.loads(read(D/"predicate-model-v2/report.json")[0])
 need(native["status"]=="PASS_ALL_IS_SET_TO1317_NATIVE_QUERY_CASES_AND_CONTROLS"and pure["status"]=="PASS_COMPLETE_IS_SET_TO1317_PURE_READBACK"and model["status"]=="PASS_ALL_IS_SET_TO1317_FIXED_HIA_PREDICATE_MODELS_ONLY","all three actual final stages")
 need(native["execution"]==pure["execution"]and native["execution"]["cases"]==4717 and native["execution"]["original_queries"]==18868 and native["execution"]["frames"]==115406 and native["execution"]["owner_reads"]==259168,"all exact actual and pure denominators")
 need(model["cases"]==4717 and model["query_calls"]==18868 and model["semantic_rejections"]==10,"complete actual predicate model")
 # Complete external raw inventory, independently rehashed. This is NOT included in Git payload.
 external=[]
 raw_roots=[D/"reference-v1",D/"size-reference-v1",D/"predicate-model-v1",D/"predicate-model-v2",D/"native-qualification-v2",D/"pure-readback-v1"]
 for root in raw_roots:
  files=[]
  for p in sorted(root.rglob("*")):
   if p.is_file():
    raw,st=read(p);files.append(dict(path=str(p.relative_to(root)),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(st.st_mode)))
  external.append(dict(root=str(root),files=files,bytes=sum(x["bytes"]for x in files),file_count=len(files)))
 raw=enc(external);write(O/"external-complete-original-files.json",raw)
 external_summary=dict(schema="is-set-to1317-external-raw-pending-v1",complete_index_path=str(O/"external-complete-original-files.json"),complete_index_bytes=len(raw),complete_index_sha256=sha(raw),roots=[{k:v for k,v in x.items()if k!="files"}for x in external],all_original_files_independently_rehashed=True,full_raw_available_on_host=True,raw_archive_created=False,raw_archive_uploaded_to_GitHub=False,this_payload_self_contained_raw_restore=False)
 add_raw(E+"/external-raw-status.json",enc(external_summary))
 # All native physical members must match the executed producer manifest exactly.
 physical=json.loads(read(D/"native-qualification-v2/complete-physical-files.json",native["complete_physical_files_sha256"])[0]);actual={x["path"]:x for x in next(x for x in external if x["root"]==str(D/"native-qualification-v2"))["files"]if x["path"].startswith("children/")}
 need(set(actual)=={x["path"]for x in physical}and all(actual[x["path"]]==x for x in physical),"full unchanged native physical census")
 first=json.loads((D/"reference-v1/observations.jsonl").open().readline());fields=sorted(first["before"]["left"]);need(len(fields)==15,"actual15 perTensor reference fields")
 report=dict(status="PASS_COMPLETE_VERIFICATION_CODE_AND_SMALL_ACTUAL_RESULTS_PACKET",source_sha256=native["source_sha256"],native_sha256=native["native_sha256"],build_sha256=native["build_sha256"],functions=1317,production_files=len(production),reference_cases=4717,reference_parts=[4262,455],queries=18868,extra_queries=7,bad_packets=34,frames=115406,owner_reads=259168,fields_per_tensor=fields,pair_relations=["same_tensor","same_storage","same_gradient_tensor"],source_only_refusals=34,model_semantic_refusals=10,model_actual_pass=True,native_actual_pass=True,pure_actual_pass=True,
  same_ELF_source_build=True,old_native_system_python_guard_failure_preserved=True,source_roots_unmodified=True,old144_qualification_transferred=False,candidate_cold_builds=1,full_upstream_schema_qualified=False,external_raw_manifest=external_summary,source_root_eca03bb1_already_published_by_root=True)
 readme="""# Tensor.is_set_to: independent 1317 qualification

This packet publishes complete verification production code and small actual results for source f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79, actual ELF f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71. The independent 1317 HIA source/build packet was published by the root agent at eca03bb1793b179ba6a046393b963137b6f5003e; this packet does not replace or duplicate that frozen source.

Two separately executed fixed Torch references contain 4262 original cases and 455 additional size-only boundaries. All 4717 cases and 18868 original queries passed the actual HIA predicate model and the actual native image, followed by full pure physical replay. The native and pure observations include seven additional query controls and34 malformed/invalid-handle/transaction cases,115406 complete frames and259168 full Owner reads. Every query preserves full logical Owner bytes, length and liveness; transport mapping addresses are independently recorded under the frozen successful-metadata protocol. Failed packets compare the whole Owner dictionary including its address.

Each Tensor has15 exact reference snapshot fields, together with three pair identity relations. Logical storage offsets are decoded using the actual existing F64 empty-offset tag, including large empty offsets; equality distinguishes Storage identity from equal data, Version identity and gradient graph identity. Data aliases with independently incremented Version, detached aliases, self/clone/contiguous identity-or-copy, stale views and existing retained gradients are included.

The unchanged original34 source/authority rejection controls and ten real HIA semantic damage controls are preserved. The first native launcher used system Python and was rejected by the frozen CPython3.12 guard before any native Session. Its complete failure authority remains here. The corrected launcher changed only the interpreter and output directory; no source, reference, assertion or budget changed. The first predicate model was retained separately; the fixed3.12 rerun produced the same233988088 result bytes with SHAe79747ce5ee672df07a1fd3f0bcd11e04653a27e0e0382e318f1d19b112294db. Its model scope is descriptor predicates, not a substitute for actual entry/Owner execution.

This is a bounded Linux CPU rank0–4/public dtype0,1,2,4,5,6 qualification, not full PyTorch schema parity, generic cross-dtype Storage reinterpretation, all ranks/devices/layouts, or full frontend coverage. Old144 results are not transferred. One actual new1317 cold build is admitted; no double-cold claim is made.

Large reference observations, individual model results, the complete physical-file manifest, pure physical-input inventory and complete native/pure raw data are deliberately external to this small payload. external-raw-status.json gives a complete independently rehashed inventory identity and current host roots. No raw archive is created or uploaded by this packet, and it does not claim GitHub can restore all raw originals. Every original remains preserved.
"""
 add_raw(E+"/README.md",readme.encode());add_raw(E+"/report.json",enc(report));add_raw(E+"/complete-small-originals.json",enc(originals))
 manifest=dict(schema="heptatorch.complete-small-code-results-publication.v1",entries=[members[k]for k in sorted(members)],files=len(members),production_files=len(production),all_utf8=True,full_raw_in_payload=False)
 write(O/"manifest.json",enc(manifest));entries=[];large=[]
 for row in members.values():
  if row["bytes"]>65536:large.append(dict(row,physical_path=str(P/row["path"])))
 write(O/"large-utf8-entries.json",enc(large))

 for rel,row in sorted(members.items()):
  raw=(P/rel).read_bytes();need(sha(raw)==row["sha256"]and gitsha(raw)==row["git_blob_sha1"]and len(raw)==row["bytes"],"every original payload full readback")
  entries.append(dict(path=rel,mode=row["mode"],type="blob",content=raw.decode("utf8")))
 write(O/"tree-entries.json",enc(entries));write(O/"report.json",enc(report))
 transport=[]
 for label,path in (("manifest",O/"manifest.json"),("tree-entries",O/"tree-entries.json"),("report",O/"report.json")):
  original=path.read_bytes();compressed=zlib.compress(original,9);need(zlib.decompress(compressed)==original,"complete metadata zlib roundtrip")
  dest=O/"metadata-transport-v1"/label;dest.mkdir(parents=True);rows=[]
  write(dest/"complete-original.zlib",compressed)
  for i,start in enumerate(range(0,len(compressed),45000)):
   part=compressed[start:start+45000];text=base64.b64encode(part);filename="chunk-%04d.txt"%i;p=dest/filename;write(p,text)
   rows.append(dict(name=filename,bytes=len(part),sha256=sha(part),base64_bytes=len(text),base64_sha256=sha(text)))
  index=dict(name=label,original_path=str(path),original_bytes=len(original),original_sha256=sha(original),codec="zlib-deflate",compressed_path=str(dest/"complete-original.zlib"),bytes=len(compressed),sha256=sha(compressed),chunk_directory=str(dest),chunks=rows)
  write(dest/"index.json",enc(index));transport.append(dict(role=label,index_path=str(dest/"index.json"),index_bytes=(dest/"index.json").stat().st_size,index_sha256=sha((dest/"index.json").read_bytes()),original_bytes=len(original),original_sha256=sha(original),compressed_bytes=len(compressed)))
 final=dict(status=report["status"],files=len(members),production_files=len(production),payload_bytes=sum(x["bytes"]for x in members.values()),external_raw_files=sum(x["file_count"]for x in external),external_raw_bytes=sum(x["bytes"]for x in external),manifest_sha256=sha((O/"manifest.json").read_bytes()),tree_entries_sha256=sha((O/"tree-entries.json").read_bytes()),transport=transport)
 write(O/"publication-summary.json",enc(final));print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":main()

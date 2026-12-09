#!/usr/bin/env python3
"""Freeze complete finished evidence and prepare a Git publication queue."""
import hashlib
import importlib.util
import io
import json
import lzma
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile

B=Path("/home/qq/heptatorch-cbbf7222-20261208")
R=B/"development"
C=R/"tools/current_runtime/empty_saved_view_lifetime"
O=B/"empty-saved-view-publication-v1"
PYTHON=B/"python312/python/bin/python3.12"
ROOTS={
 "cold-build":"empty-saved-view-lifetime-build-v1",
 "historical-witness-preflight":"empty-saved-view-witness-v1",
 "original-eight":"empty-saved-view-witness-v2",
 "historical-lifecycle-v1":"empty-saved-view-lifecycle-v1",
 "historical-lifecycle-v2":"empty-saved-view-lifecycle-v2",
 "native-lifecycle":"empty-saved-view-lifecycle-v3",
 "parent-bounds":"empty-saved-view-bounds-parent-comparison-v1",
 "native-replay":"empty-saved-view-lifecycle-readback-v1",
 "reference":"empty-saved-view-reference-v1",
 "comparison":"empty-saved-view-comparison-v1",
 "legacy-e669-witness":"empty-f32-view-ad-witness-v1",
}
SOURCE_FILES=("project.py","saved_live.hepta","source-contract.json","source-review.json",
 "witness_replay.py","fixtures.py","qualify.py","reference.py",
 "validation/bounds_parent_comparison.py","validation/replay.py","validation/run_reference.py",
 "validation/compare_reference.py","validation/retain-query-correction-v1.json",
 "validation/bounds-status-correction-v1.json","validation/verify_bundle.py","validation/package_evidence.py")
METADATA_FILES=("terminal-status.json","stdout","stderr","witness_replay.py","qualify.py","fixtures.py",
 "replay.py","reference.py","run_reference.py","compare_reference.py","observer-correction.json",
 "process.json","child-started.json","launch-intent.json")
SMALL={
 "cold-build":("report.json","candidate/projection.json"),
 "historical-witness-preflight":("failure.json",),
 "original-eight":("report.json","cold-build-readback.json","whole-file-derivation.json","source-input-manifest.json","cases/report.json"),
 "historical-lifecycle-v1":("failure.json","current-case.json"),
 "historical-lifecycle-v2":("failure.json","current-case.json"),
 "native-lifecycle":("report.json","source-input-manifest.json"),
 "parent-bounds":("report.json","constructor-dependencies.json"),
 "native-replay":("report.json",),
 "reference":("report.json","oracle-provenance.json","source-input-manifest.json","reference-capsule/reference-inputs.json"),
 "comparison":("report.json",),
}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def read(p):
 need(not p.is_symlink(),"no symlink input: "+str(p));s=p.stat()
 need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link source: "+str(p))
 b=p.read_bytes();need(len(b)==s.st_size,"complete source read")
 return b
def no_nonce(raw,name):
 if not name.endswith(".json"):return
 obj=json.loads(raw)
 def walk(x):
  if isinstance(x,dict):
   need("launch_nonce" not in x,"private launch nonce in "+name)
   for value in x.values():walk(value)
  elif isinstance(x,list):
   for value in x:walk(value)
 walk(obj)
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def collect(root,prefix,paths):
 need(root.is_dir(),"complete finished source directory: "+str(root))
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no archived symlink")
  if p.is_file():paths[prefix+"/"+str(p.relative_to(root))]=p
  else:need(p.is_dir(),"no special archived input")
def put_small(public,relative,raw,rows):
 target=public/relative;target.parent.mkdir(parents=True,exist_ok=True)
 compressed=len(raw)>60000
 if compressed:target=target.with_name(target.name+".xz");packed=lzma.compress(raw,preset=6)
 else:packed=raw
 target.write_bytes(packed)
 rows.append(dict(path=str(target.relative_to(public)),bytes=len(packed),sha256=sha(packed),
                  losslessly_compressed=compressed,original_bytes=len(raw),original_sha256=sha(raw)))

def main():
 need(__debug__,"all pack predicates enabled")
 O.mkdir(exist_ok=False);public=O/"public";public.mkdir()
 verifier_path=C/"validation/verify_bundle.py"
 spec=importlib.util.spec_from_file_location("empty_saved_archive_verifier",verifier_path)
 verifier=importlib.util.module_from_spec(spec);spec.loader.exec_module(verifier)
 paths={};root_census={}
 for alias,name in ROOTS.items():
  root=B/name;start=set(paths);collect(root,"raw/"+alias,paths)
  keys=set(paths)-start;root_census[alias]=dict(path=str(root),files=len(keys),bytes=sum(paths[k].stat().st_size for k in keys))
 for name in SOURCE_FILES:
  paths["source/tools/current_runtime/empty_saved_view_lifetime/"+name]=C/name
 for alias,name in ROOTS.items():
  meta=B/(name+"-meta")
  for filename in METADATA_FILES:
   p=meta/filename
   if p.is_file():paths["metadata/"+alias+"/"+filename]=p
 paths["metadata/cold-build/build-driver.py"]=B/"empty-saved-view-lifetime-build-driver-v1.py"
 for filename,digest in {
  "project.py":"a0fe1089e62f2a11fcfb37bddf38a9ddcdb3702f722680f63fe46f4d24d3d3d9",
  "saved_live.hepta":"e342df09e860491da117568a4a51b0d0f8f02155360e55830d776cfe0b33cd6e",
  "source-contract.json":"7ee88cbc32b003ee2d2409e350c04ce9ac1e49d175d065b141d10e895216b32e",
  "source-review.json":"7023fcc8b55f0f928e0fb76595a1b38484996b6e7ea2e7d83a7aaad262d67176"}.items():
  need(sha(read(C/filename))==digest,"root-frozen native source unmodified")
 entries={}
 for name,path in sorted(paths.items()):
  raw=read(path);no_nonce(raw,name)
  entries[name]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
 for name,digest in verifier.CRITICAL.items():need(entries[name]["sha256"]==digest,"fixed actual report digest")
 total=sum(x["bytes"] for x in entries.values())
 need(shutil.disk_usage(O).free>total*3+(512<<20),"sufficient independent archive/readback space")
 manifest=dict(schema="heptatorch.empty-saved-view.complete-evidence.v1",
  source_sha256=verifier.SOURCE,native_sha256=verifier.NATIVE,functions=938,units=17,
  entries=entries,file_count=len(entries),file_bytes=total,raw_roots=root_census,
  critical_sha256=verifier.CRITICAL,original_failed_runs_modified=False,
  scientific_execution_outputs_complete=True,transport_metadata_is_explicitly_selected=True,
  private_transport_launch_nonce_included=False,external_official_wheel_and_installed_tree_embedded=False)
 manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
 (O/"BUNDLE-MANIFEST.json").write_bytes(manifest_raw)
 archive=O/"empty-saved-view-complete.tar.xz"
 def add(tar,name,raw,mode):
  member=tarfile.TarInfo(name);member.size=len(raw);member.mode=mode
  member.uid=member.gid=member.mtime=0;member.uname=member.gname=""
  tar.addfile(member,io.BytesIO(raw))
 print(json.dumps(dict(stage="packing",files=len(entries),bytes=total)),flush=True)
 with lzma.open(archive,"wb",preset=6) as stream:
  with tarfile.open(fileobj=stream,mode="w|",format=tarfile.USTAR_FORMAT) as tar:
   add(tar,"BUNDLE-MANIFEST.json",manifest_raw,0o444)
   for name,path in sorted(paths.items()):
    raw=read(path);need(sha(raw)==entries[name]["sha256"],"source did not change while packing")
    add(tar,name,raw,entries[name]["mode"])
 archive_sha=sha(archive.read_bytes())
 verification=O/"archive-verification.json"
 command=[str(PYTHON),"-I","-S","-B",str(verifier_path),"--archive",str(archive),
          "--expected-sha256",archive_sha,"--scratch-directory",str(O),"--output",str(verification)]
 run=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800)
 (O/"archive-verification.stdout").write_bytes(run.stdout);(O/"archive-verification.stderr").write_bytes(run.stderr)
 need(run.returncode==0 and run.stderr==b"","standalone public archive verifier succeeded")
 for name,path in paths.items():need(sha(read(path))==entries[name]["sha256"],"all original raw/source files remain byte-identical")
 verified=json.loads(verification.read_bytes())
 need(verified["complete_archive_verified"] and verified["files"]==len(entries)
      and verified["file_bytes"]==total,"complete actual archive/readback census")
 small=[]
 for filename in SOURCE_FILES:
  put_small(public,"tools/current_runtime/empty_saved_view_lifetime/"+filename,read(C/filename),small)
 prefix="tools/current_runtime/empty_saved_view_lifetime/evidence/native-execution-20261209/"
 for alias,files in SMALL.items():
  for filename in files:put_small(public,prefix+alias+"/"+filename,read(B/ROOTS[alias]/filename),small)
 for name,path in paths.items():
  if name.startswith("metadata/"):put_small(public,prefix+name,read(path),small)
 put_small(public,prefix+"BUNDLE-MANIFEST.json",manifest_raw,small)
 for filename in ("archive-verification.json","archive-verification.stdout","archive-verification.stderr"):
  put_small(public,prefix+filename,read(O/filename),small)
 archive_record=dict(schema="heptatorch.empty-saved-view.archive-publication.v1",
  archive="empty-saved-view-complete.tar.xz",bytes=archive.stat().st_size,sha256=archive_sha,
  manifest_bytes=len(manifest_raw),manifest_sha256=sha(manifest_raw),complete_archive_verified=True,
  verification_sha256=sha(verification.read_bytes()),raw_roots=root_census,
  native_source_sha256=verifier.SOURCE,native_sha256=verifier.NATIVE,
  verifier_source_sha256=sha(read(verifier_path)),complete_raw_archive_uploaded_to_GitHub=False,
  GitHub_ref_mutated_by_packager=False,external_official_wheel_and_installed_tree_embedded=False)
 put_small(public,prefix+"archive.json",(json.dumps(archive_record,sort_keys=True,indent=2)+"\n").encode(),small)
 sums=archive_sha+"  empty-saved-view-complete.tar.xz\n"+sha(manifest_raw)+"  BUNDLE-MANIFEST.json\n"
 put_small(public,prefix+"SHA256SUMS",sums.encode(),small)
 readme="""# Empty SavedTensor view lifetime successor

This portion changes two native HIA functions at three sites. Its source SHA256 is SOURCE_ID and both independently cold-built ELF files have SHA256 NATIVE_ID. The recorded whole-source inverse preserves the other 936 original Threshold-parent functions. The image has 938 functions and 17 native compilation units.

## Actual completed scope

- Two fresh cold builds: 36 actual compiler/linker processes and identical sources, all 17 objects and final ELF. The original build schema does not retain compiler PIDs.
- All 8 original empty-view witnesses and all 100 original frames passed on the two real cold images. Historical 933/938 case prefixes explicitly map to these two new 938-function builds. Successful output release is required.
- All 188 public lifecycle cases passed in 188 native children: 148 positive cases, 32 Saved-Version cases and 8 nonempty bounds cases; 460 successful backwards, 64 Saved-Version refusals, 7 nonempty bounds refusals and 752 stale-handle refusals.
- All 7,794 frames and 1,844 physical owner snapshots (1,288,301,232 raw bytes) were read in full. The saved-data reader re-executes the frozen original predicates and explicitly does not claim an independent rewrite of every predicate.
- Fixed CPU Torch independently executed the same 188 cases under the existing shared lock. Every native/reference row, retained-gradient layout and complete view/activation geometry matched. The unchanged original 11 provenance checks, official wheel and all 12,567 installed immutable members (751,277,549 bytes), including both actual mapping records, were independently re-read.
- All original failures remain. The first new observer confused gradient-present opcode 59 with retain-query opcode 94; the successor fixes that query and also requires gradient absence before backward. Another observer assumed status 3 for five ordinary storage-bound failures. The real original 933 image and this successor returned identical statuses [0,2,2,2,2,2,3,3] for the same eight requests, with exact rollback on rejection. All 188 inputs, order and denominators are unchanged.

## Complete evidence

The evidence archive contains every scientific output file from all listed execution directories, current source files, preserved failed runs, and explicitly selected public transport metadata. It does not embed the externally pinned official wheel or installed Torch tree; complete raw-input custody receipts and their verification results are included. Private transport launch nonces are excluded from selected public metadata.

Run the standalone standard-library verifier with the independently published archive SHA256:

    python3 validation/verify_bundle.py --archive empty-saved-view-complete.tar.xz --expected-sha256 PUBLISHED_SHA256 --output verification.json

It checks one complete XZ stream, every regular TAR member's SHA256/size/mode, zero padding/tail, all compressed owner raw SHA256 values, the fixed report chain and all 188 native/reference rows. It executes no native code or Torch. Large JSON sidecars use lossless .json.xz; the publication index records packed and original identities.

Original numerical reports retain complete_archive_verified=false because they predate packaging. The subsequent archive-verification receipt grants archive status. Binary upload and GitHub publication are separate recorded actions.

This is a scoped lifetime fix. The later Threshold-9,680 observer successor, a different final integration image and complete PyTorch equivalence are not claimed.
""".replace("SOURCE_ID",verifier.SOURCE).replace("NATIVE_ID",verifier.NATIVE)
 put_small(public,"tools/current_runtime/empty_saved_view_lifetime/README.md",readme.encode(),small)
 index=dict(schema="heptatorch.empty-saved-view.publication-index.v1",files_excluding_this_index=list(small),
            archive=archive_record)
 put_small(public,prefix+"publication-files.json",(json.dumps(index,sort_keys=True,indent=2)+"\n").encode(),small)
 publication=dict(schema="heptatorch.empty-saved-view.publication-files.v1",status="READY_FOR_ROOT_GITHUB_PUBLICATION",
  files=small,archive=archive_record,absolute_archive_path=str(archive),public_root=str(public),
  all_original_raw_unchanged=True,GitHub_ref_mutated=False,GitHub_api_called=False)
 dump(O/"publication-files.json",publication);archive.chmod(0o444)
 print(json.dumps(dict(status=publication["status"],archive=str(archive),archive_bytes=archive.stat().st_size,
  archive_sha256=archive_sha,files=len(entries),raw_bytes=total,public_files=len(small),
  publication_manifest=str(O/"publication-files.json"),publication_manifest_sha256=sha((O/"publication-files.json").read_bytes())),sort_keys=True),flush=True)

if __name__=="__main__":main()

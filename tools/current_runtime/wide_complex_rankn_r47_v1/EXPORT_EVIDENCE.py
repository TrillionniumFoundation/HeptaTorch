#!/usr/bin/env python3
"""Freeze the first bounded wide-complex rank-N implementation and all evidence."""
import argparse,hashlib,json,lzma,tarfile,io
from pathlib import Path
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def row(p):return {"path":str(p),**pin(p.read_bytes())}
def put(p,value):
 raw=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 assert p.read_bytes()==raw
 return row(p)
def main():
 a=argparse.ArgumentParser();a.add_argument("--root",type=Path,required=True);a.add_argument("--jobs",type=Path,required=True);q=a.parse_args()
 b=q.root;p=b/"publication-v1";p.mkdir(exist_ok=False)
 ix=json.loads((b/"source-v1/STATIC_SOURCE_INDEX.json").read_bytes())
 assert row(b/"source-v1/STATIC_SOURCE_INDEX.json")["sha256"]=="f0b0fe57302cf2c339f90abf5ecaa468d19fbab34483d76fc562825468217202"
 for g,count in [("source82",82),("client14",14),("canonical_client14",14)]:
  assert len(ix[g])==count
  for r in ix[g].values():assert pin(Path(r["path"]).read_bytes())=={k:r[k] for k in ("bytes","sha256")}
 cold=json.loads((b/"cold-v1/build.json").read_bytes())
 assert cold["status"]=="PASS_NATIVE_BUILD_ONLY" and len(cold["processes"])==65 and all(v["exit_code"]==0 for v in cold["processes"])
 native=row(b/"cold-v1/heptatorch")
 assert native["sha256"]=="1f31cbe1cdb66e78884b3846bfdf86d06d9a1603e55110ca258d475c95f85074"
 native_dirs=["integer4-canonical-v1","integer24-canonical-v1","integer24-matching-v1","regression34-canonical-v1","regression34-matching-v1","target12-canonical-v1"]
 native_results=[]
 for name in native_dirs:
  r=json.loads((b/name/"REPORT.json").read_bytes())
  assert r.get("failure") is None
  assert len(r["batches"])==1 and len(r["actual_children"])==2
  if name.startswith("target12"):
   assert (r["observed"],r["matched"],r["mismatched"])==(12,0,12)
  else:
   count=4 if name.startswith("integer4") else (24 if name.startswith("integer24") else 34)
   assert (r["observed"],r["matched"],r["mismatched"])==(count,count,0)
  native_results.append({"directory":str(b/name),"report":row(b/name/"REPORT.json"),
                         **{k:r[k] for k in ("status","case_ids","client_kind","observed","matched","mismatched","elapsed_seconds","batches")}})
 controls=[]
 for f in sorted((b/"leaf-model-controls-v3").glob("*/REPORT.json")):
  r=json.loads(f.read_bytes())
  assert r["status"]=="PASS_COMPLETE_HIA_ACTUAL_OWNER_LEAF_CONTROL" and not r.get("exception")
  controls.append({"report":row(f),**{k:r[k] for k in ("control","result","error_word","byte_change_count","steps","unchanged_except_error_word")}})
 assert len(controls)==20
 for dst,src in [
  ("INTEGRATE.py","package-v1/INTEGRATE.py"),
  ("LEAF_MODEL_CONTROLS.py","model-package-v3/LEAF_MODEL_CONTROLS.py"),
  ("DIAGNOSE_CAST_MODEL.py","model-package-v1/DIAGNOSE_CAST_MODEL.py"),
  ("EXPORT_EVIDENCE.py","package-v1/EXPORT_EVIDENCE.py"),
  ("variants/LEAF_MODEL_CONTROLS.v1.py","model-package-v1/LEAF_MODEL_CONTROLS.py"),
  ("variants/LEAF_MODEL_CONTROLS.v2.py","model-package-v2/LEAF_MODEL_CONTROLS.py"),
  ("STATIC_SOURCE_INDEX.json","source-v1/STATIC_SOURCE_INDEX.json")]:
  put(p/dst,(b/src).read_bytes())
 jobs=json.loads(q.jobs.read_bytes());assert len(jobs)==8 and all(v["output_complete"] and v["terminal_publication_confirmed"] and not v["timed_out"] for v in jobs)
 put(p/"DURABLE_JOBS.json",jobs)
 structure=json.loads((b/"source-v1/REPORT.json").read_bytes())
 endpoint={"schema":"r47.wide-complex-rankn.endpoint.v1","source_index":row(b/"source-v1/STATIC_SOURCE_INDEX.json"),
           "runtime":ix["source82"]["tools/current_runtime/source/runtime.hepta"],"native":native,
           "cold_report":row(b/"cold-v1/build.json"),"source_report":row(b/"source-v1/REPORT.json"),
           "limits":ix["limits"],"image_headroom_bytes":ix["limits"]["image_bytes"]-native["bytes"],
           "compiler":cold.get("compiler"),"linker":cold.get("linker"),"original_cold_processes":65}
 put(p/"ENDPOINT_BINDING.json",endpoint)
 actual={"schema":"r47.wide-complex-rankn.actual-results.v1",
         "status":"PASS_SELECTED_ORIGINAL24_WIDE_INTEGER_AND34_REGRESSION_BOTH_CLIENTS",
         "source_index":endpoint["source_index"],"native":native,
         "selected_original_cases_per_client":58,"native_results":native_results,
         "structure":{"report":endpoint["source_report"],"maximum_ssa_slot":structure["maximum_ssa_slot"],
                      "all110_input_output_readback":structure["all110_input_output_readback"],
                      "changed_native_functions":structure["changed_native_functions"],
                      "counts":{k:ix[k] for k in ("functions","blocks","instructions","external_calls")}},
         "leaf_controls":{"positive":4,"negative":16,"reports":controls},
         "preserved_failures":{"target12_canonical":12,"dense_and_empty_backward":8,"strided_source":4,
           "first_model_harness_v1":"Wrong positive return-value expectation (public handle, not 1), incomplete error expectation, and virtual pointer indexing in expected-byte comparison.",
           "second_model_harness_v2":"Correct public return handle/error codes; expected bytearray still indexed by virtual address. Native HIA is unchanged.",
           "final_model_v3":"Expected Owner change uses original VM word addressing, exact native public handle and exact error codes. Only requires-grad field changes on disable; negative cases preserve all bytes except error word."},
         "qualification_limits":["Original24 are dense rank5/rank6 C64/C128 to bool and five integer types.",
          "The 34 regression cases cover previous C32 named views, repeated backward, mutation and rank5/rank6 controls.",
          "The 12 original target-C32 cases are still failing on this endpoint and are preserved in full.",
          "No full original3043, portable R50/R51 or full PyTorch replacement closure claim."]}
 put(p/"ACTUAL_RESULTS.json",actual)
 put(p/"README.md",b"""# Wide complex rank-N tracked leaf and integer conversion

This increment extends the current R47 HIA implementation for complex64 and
complex128 tracked rank-N leaves and conversion. The immutable base is the
joint C32 fill and wide low-rank integer endpoint with source index 1d958c1f.

## Exact implementation

INTEGRATE.py composes eight existing HIA functions and the literal-command
dtype whitelist in both complete clients. High-rank type admission remains
bounded by rank 64. Every existing graph, Owner, storage, generation, version
and geometry check stays active. All aggregate ABIs, 64 physical units and 14
original limits are unchanged. The source adds 14 instructions.

## Native evidence

Fresh original 65-process cold compilation and linking passed. Image 1f31cbe1
is 16,769,024 bytes, with 8,192 bytes remaining under the original 16 MiB limit.
Each client independently passes all 24 selected original high-rank integer
cases and all 34 previous regression cases, using the unchanged reference
observations, strict comparer, full Owner captures and native replay.

Actual Owner full-HIA controls also pass four positive and sixteen negative
checks. The controls explicitly cover unchanged enable, disabling the leaf,
illegal flag, rank 65, invalid requires state, graph kind, absent view row,
storage loss, invalid storage offset and wrong dtype. The first two harness
revisions and their mistaken expectations remain in the evidence archive.

## Remaining failure boundary

All 12 selected original high-rank complex64/128 to complex32 cases still
mismatch here. Dense/empty construction and forward conversion now match;
backward reaches a retained-gradient type gate for complex64 and an invalid
16-byte scalar load/store for complex128. Four strided source cases still
reject. These original observations and actual Owner traces are retained.

This is a scoped native implementation increment. It does not qualify the
complete original3043 population or close the full PyTorch replacement goal.
ACTUAL_RESULTS.json states exact selections, results and remaining failures;
EVIDENCE_LOCATION.json binds the full lossless archive and member index.
""")
 files={}
 evidence_dirs=native_dirs+["leaf-model-controls-v1","leaf-model-controls-v2","leaf-model-controls-v3","model-cast-1074-v1","model-cast-1272-v1"]
 for name in evidence_dirs:
  for f in sorted((b/name).rglob("*")):
   if f.is_file():files[str(f.relative_to(b))]=f
 for f in sorted((b/"source-v1").iterdir()):
  if f.is_file():files[str(f.relative_to(b))]=f
 for f in sorted((b/"cold-v1").rglob("*")):
  if f.is_file() and f.suffix in (".json",".txt",".log",".stdout",".stderr"):files[str(f.relative_to(b))]=f
 for f in sorted(b.glob("*REQUEST.json")):files[str(f.relative_to(b))]=f
 for f in [q.jobs,b/"package-v1/INTEGRATE.py",b/"model-package-v1/DIAGNOSE_CAST_MODEL.py",
           b/"model-package-v1/LEAF_MODEL_CONTROLS.py",b/"model-package-v2/LEAF_MODEL_CONTROLS.py",b/"model-package-v3/LEAF_MODEL_CONTROLS.py"]:
  files[str(f.relative_to(b))]=f
 e=b/"evidence-v1";e.mkdir(exist_ok=False)
 member_index={}
 archive=e/"EVIDENCE.tar.xz"
 with lzma.open(archive,"xb",preset=3) as xf:
  with tarfile.open(fileobj=xf,mode="w",format=tarfile.PAX_FORMAT) as tf:
   for name,f in sorted(files.items()):
    raw=f.read_bytes();member_index[name]=pin(raw)
    t=tarfile.TarInfo(name);t.size=len(raw);t.mode=0o644;t.mtime=0;t.uid=t.gid=0
    tf.addfile(t,io.BytesIO(raw))
 count=0
 with tarfile.open(archive,"r:xz") as tf:
  for member in tf:
   assert member.isfile() and member.name in member_index
   assert pin(tf.extractfile(member).read())==member_index[member.name];count+=1
 assert count==len(files)
 index=put(e/"EVIDENCE_INDEX.json",{"schema":"r47.wide-complex-rankn.lossless-evidence-index.v1","members":member_index,
            "member_count":count,"decoded_bytes":sum(v["bytes"] for v in member_index.values()),
            "all_members_readback":True,"archives_contain_native_binaries":False})
 location={"archive":row(archive),"index":index,"member_count":count,
           "decoded_bytes":sum(v["bytes"] for v in member_index.values()),"all_members_readback":True}
 put(p/"EVIDENCE_LOCATION.json",location)
 members={str(f.relative_to(p)):pin(f.read_bytes()) for f in sorted(p.rglob("*")) if f.is_file()}
 manifest=put(p/"MANIFEST.json",{"schema":"r47.wide-complex-rankn.publication.v1","members":members,
            "member_count":len(members),"source_index":endpoint["source_index"],"native":native,"evidence":location})
 print(json.dumps({"status":"PASS_FROZEN_SELECTED_WIDE_RANKN_PACKAGE","publication":str(p),"manifest":manifest,"evidence":location,"native":native},sort_keys=True),flush=True)
if __name__=="__main__":main()

"""Independent complete custody of the actual7261 source and actual72d1 physical verifier."""
import hashlib,json,stat,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/run/heptatorch-root-workbench/adam-successor-complete-root-readback")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def pairs(items):
 d={}
 for k,v in items:
  need(k not in d,"duplicate JSON key");d[k]=v
 return d
def decode(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
manifest_raw=(ROOT/"original-manifest.json").read_bytes()
need(pin(manifest_raw)=={"bytes":2268,"sha256":"2943d057e86958f77b8aac4b03e35988b88cb9ef93badd3b69cf43306db6d10e"},"complete original archive manifest")
m=decode(manifest_raw);paths=sorted((ROOT/"chunks").glob("*.bin"))
need(len(paths)==9 and [p.name for p in paths]==[f"{i:08d}.bin" for i in range(0,537622,65536)],"all exact nine chunks")
gz=b"".join(p.read_bytes() for p in paths);need(pin(gz)==m["gzip"],"complete compressed identity")
z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(gz,m["raw"]["bytes"]+1)
need(z.eof and not z.unused_data and not z.unconsumed_tail,"gzip CRC, EOF and one-member framing")
need(pin(raw)==m["raw"],"complete decompressed identity");d=decode(raw)
need(len(d["files"])==6 and len(m["files"])==6,"whole original evidence census")
recovered=ROOT/"originals";recovered.mkdir(exist_ok=False);bodies={};records=[]
for r,w in zip(d["files"],m["files"]):
 rel=PurePosixPath(r["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==r["path"],"ordinary relative member")
 need(r["path"] not in bodies and {k:v for k,v in r.items() if k!="content"}==w,"full unique original member record")
 b=r["content"].encode();need(pin(b)=={k:r[k] for k in ("bytes","sha256")} and r["mode"]==0o644,"full member identity and mode")
 out=recovered/rel;out.parent.mkdir(parents=True,exist_ok=True)
 with out.open("xb") as f:f.write(b)
 out.chmod(r["mode"]);need(out.read_bytes()==b and stat.S_IMODE(out.stat().st_mode)==r["mode"],"full restored original")
 bodies[r["path"]]=b;records.append(w)
src=decode(bodies["actual-source/source-admission.json"]);sr=decode(bodies["actual-source/report.json"])
pre=decode(bodies["actual-native-preflight/report.json"]);v=decode(bodies["actual-native-preflight/verify.stdout"])
physical=decode(bodies["actual-native-preflight/complete-physical-admission.json"])
need(not bodies["actual-native-preflight/verify.stderr"],"whole original empty stderr")
need(sr["status"]==pre["status"]=="PASS" and sr["source"]==pre["source"]==src["source"]==physical["source"],"same actual source through all full reports")
need(sr["source_proof"]==pre["source_proof"]==physical["source_proof"]==pin(bodies["actual-source/source-admission.json"]),"same whole source proof through all consumers")
need(pre["complete_build_source_verifier"]==pin(bodies["actual-native-preflight/verify.stdout"]),"complete verifier stream identity")
need(pre["physical_source_admission"]==pin(bodies["actual-native-preflight/complete-physical-admission.json"]),"complete actual physical report identity")
need(v["complete_physical_source_admission"]==physical,"every physical field is equal")
need(v["source_files"]==15 and v["total_build_inverses"]==16 and v["original_common_native_source_files"]==16 and
 v["original_Adam_native_source_files"]==22 and v["original_native_source_files"]==364 and v["patch_source_files"]==9,"all complete new and inherited source populations")
need(len(v["source_proof_corruption_controls"])==8 and len(v["closed_directory_and_mode_controls"])==2 and
 all(r["status"]=="REJECTED" for r in v["source_proof_corruption_controls"]+v["closed_directory_and_mode_controls"]),"all actual negative controls")
need(v["all_inputs_unchanged"] and v["all_source_modes_preserved"] and v["all_original_limits_and_terminal_predicates_unchanged"] and
 v["original3675_builder_gate_still_required"] and v["original1200s_phase_implementation_unchanged"] and v["original3600s_resource_profile_unchanged"],"all original complete predicates retained")
need(physical["complete_original_common3700_admission"]==src["complete_original_common3700_physical_admission"],"entire common3700 physical child preserved")
need(len(src["changed_functions"])==2 and src["unchanged_parent_functions"]==3698 and src["functions"]==3700,"only original two complete Adam tails changed")
need(sr["global_patch_capacity"]==32768 and sr["external_call_sites"]==32357 and sr["units"]==32,"original capacity and full partition")
need(len(src["all_seventeen_direct_whole_source_inverses"])==17 and len(physical["all_seventeen_physical_source_inverses"])==17,"all seventeen whole and physical source inverses")
for path in ("new_native_executed","compiler_executed","linker_executed","Torch_reference_executed","numerical_qualification_transferred"):
 need(v[path] is False,"no numeric/compiler qualification from source preflight")
need(v["full35_status"]=="OPEN" and src["full35_status"]=="OPEN","original full35 remains open")
(ROOT/"complete-preflight-evidence.json.gz").write_bytes(gz)
(ROOT/"complete-preflight-evidence.json").write_bytes(raw)
result={"schema":"heptatorch.adam-order3700.complete-preflight-independent-readback.v1","status":"PASS_COMPLETE_ORIGINAL_CUSTODY_ONLY",
 "gzip":m["gzip"],"raw":m["raw"],"members":records,"whole_original_manifest":pin(manifest_raw),
 "source":src["source"],"functions":3700,"unchanged_functions":3698,"changed_functions":src["changed_functions"],
 "all17_complete_and_physical_ancestor_inverses":True,"source_population":[5,15,16,22,364,12,25,9],
 "total_build_inverses":16,"proof_corruption_controls":8,"directory_mode_controls":2,
 "all_full_report_fields_and_member_bytes_joined":True,"source_capacity":{"external_call_sites":32357,"limit":32768,"units":32},
 "cold_or_numeric_qualification":False,"full35_status":"OPEN"}
(ROOT/"report.json").write_bytes(encode(result));print(json.dumps({"status":result["status"],"report":pin(encode(result)),
 "gzip":m["gzip"],"raw":m["raw"],"members":6,"full_build_inverses":16,"cold_or_numeric_qualification":False},sort_keys=True))

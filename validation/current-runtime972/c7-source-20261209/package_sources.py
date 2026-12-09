#!/usr/bin/env python3
"""Publish complete source-gate outputs and exact executed C7 source snapshots."""
import base64,hashlib,importlib.util,json,lzma,re,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development"
C=B/"canonical972-original35-v1/candidate";H=C/"tools/current_runtime/canonical933_admission"
OUT=B/"audit/canonical972-c7-source-publication-v2";PREFIX="validation/current-runtime972/c7-source-20261209"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def encoded(obj):return (json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def ordinary(path):
 path=Path(path).absolute();need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"ordinary package input")
 return path.read_bytes()
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
def no_transport(v,path):
 if isinstance(v,dict):
  need(not set(v).intersection(("launch_nonce","request_digest","private_key")),"private transport metadata in "+path)
  for key,child in v.items():no_transport(child,path+"/"+str(key))
 elif isinstance(v,list):
  for i,child in enumerate(v):no_transport(child,path+"/"+str(i))
def main():
 payload=json.load(sys.stdin);OUT.mkdir(parents=True,exist_ok=False);(OUT/"payloads").mkdir()
 mapping=[];originals={};rows=[]
 def mapped(path,target):
  raw=ordinary(OUT/path);mapping.append(dict(path=path,repository_path=target,bytes=len(raw),sha256=sha(raw)))
 def copy(source,relative,target):
  raw=ordinary(source);save(OUT/relative,raw);originals[str(source)]=sha(raw);mapped(relative,target)
 draft=json.loads(ordinary(B/"audit/canonical972-c7-source-draft-v2.json"))
 for relative,row in draft["files"].items():
  source=R/"tools/current_runtime/canonical972_admission"/relative
  raw=ordinary(source);need(sha(raw)==row["sha256"] and len(raw)==row["bytes"],"frozen source recipe")
  copy(source,"sources/canonical972_admission/"+relative,"tools/current_runtime/canonical972_admission/"+relative)
 copy(R/"tools/current_runtime/canonical972_admission/isolate972.py","sources/canonical972_admission/isolate972.py",
      "tools/current_runtime/canonical972_admission/isolate972.py")
 strict_sources=[p for p in (R/"tests/public_f64_sqrt_controls").iterdir() if p.is_file()]
 need(len(strict_sources)==8,"all eight strict2 helper files")
 for source in sorted(strict_sources):
  need(source.suffix in (".py",".json"),"declared companion source")
  copy(source,"sources/public_f64_sqrt_controls/"+source.name,"tests/public_f64_sqrt_controls/"+source.name)
 for source in sorted((B/"full35-coordination-c7").iterdir()):
  if source.is_file() and source.suffix in (".py",".json"):copy(source,"launchers/"+source.name,PREFIX+"/launchers/"+source.name)
 copy(B/"audit/canonical972_f64_sqrt_controls_witness_v1.py","launchers/two-f64-sqrt-control-witness.py",
      PREFIX+"/launchers/two-f64-sqrt-control-witness.py")
 reader=payload["reader"].encode();old=ordinary(Path(payload["reader_derivation"]["original_path"]))
 need(sha(old)==payload["reader_derivation"]["original_sha256"],"original integrity reader")
 restored=reader
 for edit in reversed(payload["reader_derivation"]["replacements"]):
  a,b=edit["before"].encode(),edit["after"].encode();need(restored.count(b)==1,"one reader inverse site")
  restored=restored.replace(b,a,1)
 need(restored==old,"complete old integrity reader recovered");compile(reader,"readback_artifacts.py","exec")
 save(OUT/"readback_artifacts.py",reader)
 save(OUT/"reader-derivation.json",encoded(dict(payload["reader_derivation"],derived_sha256=sha(reader))))
 save(OUT/"terminal-jobs.json",encoded(payload["terminals"]))
 terminal=payload["terminals"]["source_gates33"]
 need(terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] is True,"actual terminal gate")
 for name,text in payload["logs"].items():save(OUT/"process-logs"/name,text.encode())
 need(len(payload["logs"]["source-preflight.stdout"].encode())==4132,"complete preflight stdout")
 gate_dir=B/"canonical972-c7-source-preflight-v1";gate_raw=ordinary(gate_dir/"report.json");gate=json.loads(gate_raw)
 need(gate["status"]=="PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"])==33 and not gate["failures"]
      and all(r["status"]=="PASS_SOURCE_ADMISSION_ONLY" for r in gate["stages"]),"all33 actual source gates")
 need(gate["source_sha256"]=="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
      and gate["native_sha256"]=="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5","same actual972 source/image")
 def artifact(name,raw,origin):
  need(re.fullmatch(r"[a-z0-9-]+\.json",name) and not any(x["name"]==name for x in rows),"unique ordinary JSON artifact")
  value=json.loads(raw);no_transport(value,name);need(0<len(raw)<=64<<20,"complete bounded artifact")
  compressed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6);text=base64.b64encode(compressed);parts=[]
  for number,start in enumerate(range(0,len(text),49152)):
   part=text[start:start+49152];path="payloads/"+name+".part-%03d.b64"%number;save(OUT/path,part)
   parts.append(dict(path=path,bytes=len(part),sha256=sha(part)))
  rows.append(dict(name=name,original_path=str(origin),raw_bytes=len(raw),raw_sha256=sha(raw),
   original_status=value.get("status") if isinstance(value,dict) else None,media_type="application/json",
   xz_bytes=len(compressed),xz_sha256=sha(compressed),base64_bytes=len(text),base64_sha256=sha(text),parts=parts))
  if isinstance(origin,Path):originals[str(origin)]=sha(raw)
 gate_files=[]
 for path in sorted(gate_dir.iterdir()):
  need(path.is_file() and path.suffix==".json","complete source gate output")
  raw=ordinary(path);artifact("source-gate-"+path.stem.replace("_","-").lower()+".json",raw,path)
  gate_files.append(dict(name=path.name,bytes=len(raw),sha256=sha(raw)))
 for name in ("actual-profile.json","run-config.json","derivations.json","source-transition.json","source-inverse.json","semantic-native-policy.json"):
  artifact("executed-"+name,ordinary(H/name),H/name)
 prepared=B/"canonical972-c7-preparation-v2/report.json";artifact("complete-preparation-report.json",ordinary(prepared),prepared)
 config=json.loads(ordinary(H/"run-config.json"));proofs=json.loads(ordinary(H/"derivations.json"))
 original=Path(config["original_repository"]);sources={}
 for relative,proof in proofs["files"].items():
  actual,old=ordinary(C/relative),ordinary(original/relative)
  need(sha(actual)==proof["derived_sha256"] and sha(old)==proof["original_sha256"],"complete actual and original observer")
  inverse=actual
  for stage in reversed(proof["stages"]):
   need(sha(inverse)==stage["derived_sha256"],"complete stage output")
   for edit in reversed(stage["replacements"]):
    a,b=edit["before"].encode(),edit["after"].encode();need(edit["count"]==1 and inverse.count(b)==1,"one observer inverse")
    inverse=inverse.replace(b,a,1)
   need(sha(inverse)==stage["original_sha256"],"complete stage predecessor")
  need(inverse==old,"all original changed source bytes recovered")
  sources[relative]=dict(original_path=str(original/relative),executed_path=str(C/relative),
   original_bytes=len(old),original_sha256=sha(old),original_utf8=old.decode(),
   executed_bytes=len(actual),executed_sha256=sha(actual),executed_utf8=actual.decode(),whole_file_inverse_exact=True)
  originals[str(C/relative)],originals[str(original/relative)]=sha(actual),sha(old)
 need(len(sources)==51,"all51 changed observer files included")
 artifact("complete-executed-observer-sources.json",encoded(dict(status="EXACT_SOURCE_SNAPSHOT_ONLY",
  files=sources,original_registered_files=206,changed_files=51,unchanged_registered_files=155,numeric_execution_performed=False)),
  "synthesized exact original and executed byte container")
 helpers={}
 for relative,pin in config["helper_inputs"].items():
  raw=ordinary(C/relative);need(sha(raw)==pin,"complete frozen executed helper")
  helpers[relative]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE((C/relative).stat().st_mode),utf8=raw.decode())
  originals[str(C/relative)]=sha(raw)
 artifact("complete-executed-helper-sources.json",encoded(dict(status="EXACT_SOURCE_SNAPSHOT_ONLY",files=helpers,numeric_execution_performed=False)),
          "synthesized complete executed helper bytes")
 failed=B/"canonical972-c7-preparation-v1/failed-source-inputs";history={}
 for path in sorted(failed.rglob("*")):
  if path.is_file():
   raw=ordinary(path);history[path.relative_to(failed).as_posix()]=dict(bytes=len(raw),sha256=sha(raw),utf8=raw.decode());originals[str(path)]=sha(raw)
 artifact("historical-preparation-failure-sources.json",encoded(dict(status="HISTORICAL_PREPARATION_FAILED_RETAINED",
  files=history,actual_failure_before_numerical_execution=True,original_failure_not_relabelled=True)),"complete failed preparation source bytes")
 for name,path in (
  ("copied-reference-locator-retirement.json",B/"canonical972-c7-preparation-v2/historical-reference-locators-v2/manifest.json"),
  ("original-f64-sqrt-refusal-sites.json",B/"audit/canonical972-f64-sqrt-refusal-sites-v1.json")):
  artifact(name,ordinary(path),path)
 capsule=dict(schema="heptatorch.lossless-build-source-capsule.v1",reports=rows,
  qualification_performed_by_capsule_reader=False,full_native_raw_included=False,
  complete_source_gate_raw_output_files=gate_files,complete_source_gate_output_bytes_included=True,
  complete_51_original_and_derived_observer_sources_included=True,complete_declared_executed_helper_sources_included=True,
  all33_actual_source_gates_passed=True,native_or_Torch_qualification_transferred=False,
  compiled_objects_ELF_and_numerical_raw_not_included_here=True)
 save(OUT/"artifact-capsule.json",encoded(capsule));capsule_sha=sha(ordinary(OUT/"artifact-capsule.json"))
 scope=dict(schema="heptatorch.canonical972.C7-source-publication-scope.v1",
  status="ACTUAL33_SOURCE_GATES_PASS_NUMERICAL_QUALIFICATION_SEPARATE",functions=972,units=21,
  source_sha256=gate["source_sha256"],native_sha256=gate["native_sha256"],
  build_sha256="15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768",
  original_source_gates=31,additional_explicit_source_gates=2,total_source_gates=33,
  original_source_files=205,additional_original_constructor_file=1,whole_file_inverse_files=206,
  changed_files=51,source_replacement_sites=235,original35_groups=35,original35_cases=16365,
  additional_F64_cases=1124,additional_F64_sessions=1175,source_preflight_report_sha256=sha(gate_raw),
  complete_gate_output_files=len(gate_files),original_v4_29of35_FAILURE_preserved=True,
  source_only_preparation_failures_preserved=True,new_two_F64_sqrt_controls_require_their_own_numerical_qualification=True,
  numerical_qualification_granted_by_this_capsule=False,full_pytorch_rewrite_complete=False)
 save(OUT/"scope.json",encoded(scope))
 s=importlib.util.spec_from_file_location("C7_exact_source_capsule_reader",OUT/"readback_artifacts.py")
 m=importlib.util.module_from_spec(s);s.loader.exec_module(m);verification=m.read(OUT,capsule_sha)
 need(len(verification["reports"])==len(rows),"every complete artifact actually decoded and hashed")
 for path,pin in originals.items():need(sha(ordinary(Path(path)))==pin,"original changed during snapshot")
 verification.update(all_original_artifacts_rehashed_unchanged=True,
  original_artifact_files_rechecked=len(originals),full33_source_result_count_preserved=True)
 save(OUT/"verification.json",encoded(verification))
 readme=("# Canonical972 C7 source admission\n\n"
  "All 31 original source gates plus 2 explicit new source gates passed on the actual972/21-object image. "
  "This capsule grants no numerical PASS. Original35 remains 35 groups / 16,365 cases; the separate F64 "
  "gate remains 1,124 cases / 1,175 sessions.\n\n"
  "Every source-gate output file, all 51 original and derived observer files, every declared executed helper, "
  "full 206-file inverse metadata and the failed preparation sources are preserved losslessly. The original "
  "933 v4 29/35 failure is not relabelled. The two newly implemented F64 sqrt controls retain the exact "
  "original request bytes and require separate strict Torch, owner/lifetime, release and raw Replay results.\n\n"
  "Verify and optionally restore the exact JSON artifacts without native, Torch or source execution:\n\n"
  "    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 "+capsule_sha+" --output restored\n\n"
  "The readback PASS describes exact stored bytes only. Original PASS/FAIL status words are preserved. "
  "Compiled objects, ELF and numerical raw journals are separate artifacts and are not included here. "
  "Unchanged historical observers remain identified by the complete original input manifest and Git commit.\n")
 save(OUT/"README.md",readme.encode());copy(Path(__file__).resolve(),"package_sources.py",PREFIX+"/package_sources.py")
 already={row["path"] for row in mapping}
 for path in sorted(OUT.rglob("*")):
  if path.is_file():
   relative=path.relative_to(OUT).as_posix()
   if relative not in already:mapped(relative,PREFIX+"/"+relative)
 manifest=dict(schema="heptatorch.canonical972.C7-source-publication-manifest.v1",source_root=str(OUT),
  files=sorted(mapping,key=lambda row:row["path"]),capsule_sha256=capsule_sha,complete_artifacts=len(rows),scope=scope)
 save(OUT/"publication-manifest.json",encoded(manifest))
 index=dict(source_root=str(OUT),files=manifest["files"],full_manifest=dict(
  path=str(OUT/"publication-manifest.json"),bytes=len(ordinary(OUT/"publication-manifest.json")),
  sha256=sha(ordinary(OUT/"publication-manifest.json"))))
 target=B/"audit/canonical972-c7-source-publication-v2-index.json";save(target,encoded(index))
 print(json.dumps(dict(status="PASS_EXACT_C7_SOURCE_CAPSULE_ONLY",files=len(mapping),complete_artifacts=len(rows),
  source_gates=33,observer_files=51,helper_files=len(helpers),capsule_sha256=capsule_sha,index_path=str(target),
  index_sha256=sha(ordinary(target)),manifest_sha256=sha(ordinary(OUT/"publication-manifest.json")),
  verification_sha256=sha(ordinary(OUT/"verification.json")))),flush=True)
if __name__=="__main__":main()

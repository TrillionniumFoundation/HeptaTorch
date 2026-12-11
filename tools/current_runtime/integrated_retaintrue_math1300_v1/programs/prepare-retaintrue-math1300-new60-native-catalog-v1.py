#!/usr/bin/env python3
"""Read-only capture of complete fixed new60 model catalogs; no model/native/reference execution."""
import hashlib,importlib.util,json,sys,time
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");E=B/"targeted-grad-retaintrue-saved-errors-draft-v1";M=B/"integrated-retaintrue-math1300-draft-v1/new60-model-v1";O=B/"integrated-retaintrue-math1300-draft-v1/native-new60-catalog-v1"
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
P=B/"continuation-inputs/replay-targeted-retaintrue1271-native-model250-v1.py";PIN="77d266b369ca7d44894b81df3c2bc4a91a86127d57ca7c2291b40166900dcd29"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
# BEGIN RETAINTRUE MATH1300 CATALOG COMPLETE INVERSE
def _verify_whole_harness_inverse():
 path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-retaintrue-math1300-new60-native-catalog-v1-derivation.json");raw=path.read_bytes();need(sha(raw)=="4899fb6314ae54eb26e0b691adf34436ed9d8a3a103e143c41e52cd00fcf4fc7","entire new harness derivation");d=json.loads(raw)
 previous=Path(d["previous_path"]);old=previous.read_bytes();need(sha(old)==d["previous_sha256"],"entire original harness source");text=Path(__file__).read_text()
 a=text.index("# BEGIN RETAINTRUE MATH1300 CATALOG COMPLETE INVERSE\n");z=text.index("# END RETAINTRUE MATH1300 CATALOG COMPLETE INVERSE\n")+len("# END RETAINTRUE MATH1300 CATALOG COMPLETE INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire new source core")
 for e in reversed(d["edits"]):
  need(core.count(e["after"])==e["count"],"whole harness inverse occurrence");core=core.replace(e["after"],e["before"],e["count"])
 need(core.encode()==old,"whole original harness including numerical Owner and budget predicates restored")
 for filename,contents in (("complete-previous-harness.py",old),("whole-new-harness-derivation.json",raw)):
  with (O/filename).open("xb")as f:f.write(contents)
 return [(path,raw),(previous,old)]
# END RETAINTRUE MATH1300 CATALOG COMPLETE INVERSE
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and"torch"not in sys.modules,"isolated metadata reader")
 O.mkdir(exist_ok=False);raw=P.read_bytes();need(sha(raw)==PIN,"complete frozen native reader")
 spec=importlib.util.spec_from_file_location("new60_catalog_reader",P);p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;exec(compile(raw,str(P),"exec"),p.__dict__)
 p.read(Path(__file__));p.read(P,PIN)
 for path,contents in _verify_whole_harness_inverse():need(p.read(path,sha(contents))==contents,"whole catalog harness inverse")
 helper=p.module(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-retaintrue-math1300-source-v1.py"),"d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb","catalog_math1300_complete_source_admission");candidate,admission=helper.admit(p.read);need(sha(candidate)==SOURCE,"same complete source for model catalog");p.save(O/"source-admission.json",admission)
 model=json.loads(p.read(M/"report.json","be6ba6b2b635c0ce51924fea98d929ae30d491f0bab373a65e480c8cf97df22c"))
 p.authority(M,"d8de0e5562172ecf4a0df2aaa29a96808e49c0f1e87bc8cbb5e9b2494cce1742","97caa8576d8d50ac1c8941ec5c071480ca051b63f4696b39c63794724408b013","1a267274706-10ced-add7")
 need(model["status"]=="PASS_FULL_NEW60_REAL_HIA_MODEL_ONLY"and model["source_sha256"]==SOURCE and model["cases"]==60 and model["calls"]==160 and model["frames"]==1716 and model["failures"]==[] and model["different_cases"]==model["difference_count"]==0,"actual full model result")
 reference=[json.loads(x)for x in p.read(E/"reference-v1/observations.jsonl","fbd96777472d872ae0b4e9b46bfc8a8713e20ee29c936189b85d5e28e16837f1").splitlines()]
 inputs=json.loads(p.read(M/"complete-inputs.json","292282a56bdb5b91d4e9ca0e1d57fcf2a1c2660df76602639ed59225eb36a826"))
 for path,row in inputs.items():need(len(p.read(Path(path),row["sha256"]))==row["bytes"],"all actual model input bytes")
 rows=[];frames=[];initial="68db141a96221458a51bbcb9e5297fd358d0d6652f2077d63e119d2baeb2b10f"
 for i,r in enumerate(model["case_results"]):
  need(r["index"]==i and r["status"]=="PASS_PURE_HIA_FIXED_REFERENCE_CASE"and r["differences"]==0,"all original case order")
  d=M/("case-%04d"%i);comparison=p.read(d/"comparison.json",r["report_sha256"]);q=json.loads(comparison)
  need(q["case"]==i and q["source_sha256"]==SOURCE and q["differences"]==[] and q["first_difference"]is None and q["frames"]==r["frames"] and len(q["rounds"])==r["rounds"],"complete source-bound comparison")
  ref=p.read(d/"complete-fixed-reference.json");need(json.loads(ref)==reference[i],"complete fixed reference preserved")
  physical=p.read(d/"report.json");x=json.loads(physical)
  need(x["status"]=="PASS_PURE_BOUNDED_CASE_ONLY"and len(x["frames"])==r["frames"]and x["frames"][0]["before_owner_sha256"]==initial,"all complete physical frames")
  need(all(type(z["semantic_error_committed"])is bool for z in x["frames"]),"every explicit semantic commit field")
  need(sum(z["label"].endswith("-targeted")for z in x["frames"])==r["rounds"],"all actual targeted calls")
  frames.extend(x["frames"]);rows.append(dict(index=i,directory=str(d),physical_report_sha256=sha(physical),physical_report_bytes=len(physical),comparison_sha256=sha(comparison),comparison_bytes=len(comparison),reference_sha256=sha(ref),reference_bytes=len(ref),frames=len(x["frames"]),calls=r["rounds"]))
 targeted=[z for z in frames if z["label"].endswith("-targeted")]
 statuses={str(n):sum(z["status"]==n for z in targeted)for n in(0,6,10)}
 need(len(rows)==60 and len(frames)==1716 and len(targeted)==160 and statuses==model["targeted_status_counts"]=={"0":72,"6":48,"10":40},"whole actual recorded denominator")
 need(sum(z["semantic_error_committed"]for z in frames)==58 and sum(z["status"]!=0 and not z["semantic_error_committed"]for z in frames)==38,"complete model actual effect and rollback census")
 for path,r in list(p.WATCH.items()):need(len(p.read(Path(path),r["sha256"]))==r["bytes"],"all metadata inputs unchanged")
 report=dict(status="PASS_COMPLETE_EXISTING_NEW60_MODEL_CATALOG_READBACK_ONLY",source_sha256=SOURCE,cases=60,calls=160,model_frames=1716,public_prelude_per_case=17,total_native_frames_required=2736,semantic_error_commits=58,ordinary_error_rollbacks=38,targeted_status_counts=statuses,case_catalog=rows,all_existing_model_inputs_unchanged=True,model_executed=False,native_executed=False,Torch_executed=False)
 p.save(O/"catalog.json",report);p.save(O/"complete-inputs.json",p.WATCH)
 print(json.dumps(dict(status=report["status"],catalog_bytes=(O/"catalog.json").stat().st_size,catalog_sha256=sha((O/"catalog.json").read_bytes()),cases=60,calls=160,model_frames=1716,total_native_frames_required=2736)),flush=True)
if __name__=="__main__":main()

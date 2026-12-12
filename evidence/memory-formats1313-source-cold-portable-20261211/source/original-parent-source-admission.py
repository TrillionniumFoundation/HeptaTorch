#!/usr/bin/env python3
"""Read-only full physical ancestry and actual source admission for independent1300."""
import hashlib,importlib.util,json,sys
from pathlib import Path
S=Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1300-draft-v1/source-v1")
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
PARENT="f72d34c17c40737d243a61c7165932598bb04ca00e6f370461ef3f86790bbad9"
PINS={
  "report.json": "c372261308abd84fea4badd62761a45de4831ba2c2e9a5295475d5881aada0b5",
  "input-inventory.json": "c20dcae71903a8be4f10e0536de13bd3c00866baa27d7a7e7a5161e07f5ed75f",
  "partition/manifest.json": "511ec9cd799d5d21db39b6f2991db2e14ad7ce5f364d7c22de950d79adba5195",
  "retained-retaintrue-contract.json": "a29f76d4710a1367505c78c2a887a686cd611a7b78334b8d720cee14f9ab0342",
  "full-ancestor-inverses.json": "e22d675a838590845926196afb1c63f1b66902ffa14ca37f1a56b97d499f6f32",
  "source-controls.json": "58ae6715363d778f38f245c9058a8b75baedb989b5bfeed8c595975491613811",
  "whole-source-derivation.json": "e72cf38fe3317b2adaafaad3fc39540621b83d89970d2642def44b872172ad16",
  "all-function-ssa.json": "c435c049e48a2259cf925c7f9a6596c0f864600303606a1b30d3b7d00941c642",
  "actual-authority-raw-v1.json": "00c70f13ad55455963286022ffbcea604f50c1cb72a535c6dc18d26f8e6f9a46",
  "actual-retention-release-gate-proof.json": "00c49345d78bc6d03e362987443029e44e0bd10ed6c5fda73c2885a005f51010"
}
GENERATOR=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1300-source-v1.py")
GENERATOR_SHA="5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,msg):
 if not v:raise AssertionError(msg)
def module(path,pin,name,read):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
# BEGIN MATH1300 ADMISSION WHOLE INVERSE
def _verify_whole_helper_inverse(read):
 raw=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-retaintrue-math1300-source-v1-derivation.json"),"4c6f02fcb0bac3c76882d52ba2ec490686713a8f7d86b56bc1cd46377cd91d3d");d=json.loads(raw)
 previous=read(Path(d["previous_path"]),d["previous_sha256"]);current=read(Path(__file__).resolve()).decode()
 start=current.index("# BEGIN MATH1300 ADMISSION WHOLE INVERSE\n");end=current.index("# END MATH1300 ADMISSION WHOLE INVERSE\n")+len("# END MATH1300 ADMISSION WHOLE INVERSE\n")
 core=current[:start]+current[end:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"complete final source admission core")
 for edit in reversed(d["edits"]):
  need(core.count(edit["after"])==edit["count"],"full source admission inverse occurrence");core=core.replace(edit["after"],edit["before"],edit["count"])
 need(core.encode()==previous,"all earlier source admission predicates restored")
# END MATH1300 ADMISSION WHOLE INVERSE
def admit(read):
 _verify_whole_helper_inverse(read)
 raw=read(S/"aggregate.hepta",SOURCE);parent=read(S/"complete-parent.hepta",PARENT)
 g=module(GENERATOR,GENERATOR_SHA,"frozen_independent1300_source_generator",read)
 chain=g.verify_complete_ancestry(raw,read)
 need(sha(chain["restored893"])=="893e136ca7fefabeb0af08b3ac8f4109f7c68f2b15c583184d2a8bb2ad9b5b20"and chain["old_qualification_transferred"]is False,"complete physical repaired893e ancestry")
 for p,contents in list(g.g.WATCH.items()):need(read(p,sha(contents))==contents,"whole source framework import dependencies")
 files={name:read(S/name,pin)for name,pin in PINS.items()}
 report=json.loads(files["report.json"]);proof=json.loads(files["whole-source-derivation.json"]);contract=json.loads(files["retained-retaintrue-contract.json"]);controls=json.loads(files["source-controls.json"])
 need(report["status"]=="PASS_RETAINTRUE_MATH1300_COMPLETE_SOURCE_INVERSE_PARSER_SSA_PARTITION_ONLY"and report["source_sha256"]==SOURCE and report["parent_sha256"]==PARENT and report["functions"]==1300 and report["physical_units"]==26 and report["unchanged_complete_functions"]==1299 and report["whole_parent_byte_inverse"]is True and report["whole_parent_chain_to_bb89_and_repaired893e"]is True and report["old_qualification_transferred"]is False,"whole actual independent source report")
 need(report["mathematical_case171_historical_parent_failure_preserved"]is True and report["mathematical_qualification_claimed"]is False,"historical mathematics failure preserved; own candidate still needs complete numerical qualification")
 need(proof["source_sha256"]==SOURCE and proof["parent_sha256"]==PARENT and proof["functions"]==1300 and proof["added_functions"]==[] and len(proof["changed_functions"])==1,"whole single changed source derivation")
 build=module(S/"build.py",BUILD,"retaintrue1300_source_admission_build",read);parsed=build.parse_source(raw);old=build.parse_source(parent)["definitions"];new=parsed["definitions"]
 row=proof["changed_functions"][0];name=row["name"]
 need(name=="native_targeted_grad_error_single_request"and parsed["functions"]==len(old)==1300 and set(new)==set(old)and {n for n in old if old[n]!=new[n]}=={name},"only exact full guard changed")
 before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"])
 need(before==old[name]and after==new[name]and sha(before)=="0ddbd93fa9abe94b5f4c97a9c1b58d9d6f68238bf4a00573aa7f0a6848c6b91b"and sha(after)=="cc577a4d34c7e7d1fcd426d107c55fc9f7bf8dc5a7d264c57f81e15c8732f828","exact1903 byte guard identities")
 x=before.decode()
 for edit in row["edits"]:
  need(edit["count"]==1 and edit["before"]and edit["after"]and x.count(edit["before"])==1,"serialized source edit complete occurrence");x=x.replace(edit["before"],edit["after"],1)
 need(x.encode()==after,"serialized whole forward edit")
 for edit in reversed(row["edits"]):
  need(x.count(edit["after"])==1,"serialized inverse occurrence");x=x.replace(edit["after"],edit["before"],1)
 need(x.encode()==before and raw.count(after)==1 and raw.replace(after,before,1)==parent,"whole f72 exact source inverse")
 need(controls["variants"]==report["source_variants"]==9 and controls["refusals"]==report["source_refusals"]==18 and controls["not_runtime_semantic_tests"]is True,"all nine source identity controls and18 refusals preserved")
 need(len(controls["records"])==9 and all(len(x["rejections"])==2 for x in controls["records"]),"complete refusal rows")
 for path,row in json.loads(files["input-inventory.json"]).items():need(len(read(Path(path),row["sha256"]))==row["bytes"],"whole immutable source input")
 for name,pin in(("owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),("step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171")):read(S/name,pin)
 manifest=json.loads(files["partition/manifest.json"]);need(manifest["runtime"]["sha256"]==SOURCE and len(manifest["units"])==26 and read(S/"partition/runtime.hepta",SOURCE)==raw,"all26 original physical partitions")
 for unit in manifest["units"]:read(S/"partition"/unit["path"],unit["sha256"])
 runtime,units,summary=build.check_sources(manifest,S/"partition",read)
 need(runtime==raw and len(units)==26 and summary==report["partition_summary"]and build.LIMITS["parameters"]==16,"complete original full source/partition validator")
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1300 and contract["retention_mode_domain"]==[0,1]and contract["whole_original_cases"]==250 and contract["whole_original_rounds"]==1000 and contract["new_reference_cases"]==60 and contract["new_reference_calls"]==160 and contract["single96byte_request_only"]is True and contract["actual_prefix_effect_flag_required"]is True and contract["all_cleanup_and_state_header_guards_unchanged"]is True and contract["native_qualification_transferred"]is False,"unchanged bounded real-effect guard contract")
 aa=json.loads(files["actual-authority-raw-v1.json"])
 def one(key):
  vals=[v["text"]for v in aa[key]["content"]if v["type"]=="text"];need(len(vals)==1,"complete raw authority text");return json.loads(vals[0])
 terminal,output=one("status"),one("output")
 need(terminal["job_id"]==output["job_id"]=="1a26723b171-10ced-adb4"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"own actual complete source authority")
 for key in("stdout","stderr"):
  item=output[key];data=bytes.fromhex(item["bytes_hex"]);need(item["offset"]==0 and item["eof"]is True and item["size"]==item["next_offset"]==len(data)and item["text"].encode()==data and terminal["log_bytes"][key]["seen"]==terminal["log_bytes"][key]["stored"]==len(data)and terminal["log_errors"][key]is None and terminal["log_truncated"][key]is False and terminal["log_synced"][key]is True,"complete actual source stream")
 need(output["stderr"]["size"]==0 and json.loads(output["stdout"]["text"])==report,"actual entire source report emitted")
 return raw,dict(source_sha256=SOURCE,parent_sha256=PARENT,functions=1300,physical_units=26,unchanged_functions=1299,whole_parent_and_893e_inverses=True,stages=chain["stages"],old_qualification_transferred=False,mathematical_case171_historical_parent_failure_preserved=True,mathematical_qualification_claimed=False)

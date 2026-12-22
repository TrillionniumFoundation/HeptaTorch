"""Recheck a complete fixed activation population with the original captured wire."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
SPEC = {'scope': 'mishselu752', 'files': 6876, 'scientific_bytes': 176226252, 'auxiliary_files': 3, 'manifest': {'bytes': 6867737, 'sha256': '57da34c7dd7ab76601aec89674b0c33c5de883d7a4568d528b0cb0450401eb97'}, 'inventory': {'bytes': 5586259, 'path': '/var/tmp/HeptaTorch-mish-selu752-handoff-r36-v2/scientific-inputs.json', 'sha256': '38292fc5369bb3a2bbd84b161bb2a9d1b454952a9497db7a53a3b3468f697437'}, 'handoff': {'path': '/var/tmp/HeptaTorch-mish-selu752-handoff-r36-v2/handoff.json', 'bytes': 7522, 'sha256': '8d92135793c416122f98f51da22927a6588d7604a33e76557a06872fba4eaa85'}, 'scientific': {'cases': 752, 'compared_fields': 366352, 'frames': 70960, 'passed': 752, 'raised': 32, 'returned': 720, 'sessions': 752}, 'profile': {'path': '/var/tmp/HeptaTorch-root-mish-selu-f32-v1/candidate-v1/profile.json', 'bytes': 3461, 'sha256': 'df1443497d99ae0b9bf59efe75462e25dac70da5642492d5141713ac1a422892'}, 'derivation': {'path': '/var/tmp/HeptaTorch-root-mish-selu-f32-v1/candidate-v1/report.json', 'bytes': 7525, 'sha256': '33057d1ebfef46ee47cc854e49a46b63b95a17404fd655582c320047c0ea94b5'}, 'freeze': {'path': '/var/tmp/HeptaTorch-root-mish-selu-f32-v1/frozen-v1/freeze.json', 'bytes': 5219, 'sha256': '1708de23e9585dec70b176714384a7d84be811f0d1d1786976a8c6330629417c'}, 'append_bytes': {'_functional.py': 490, 'nn.py': 798}, 'products': {'build': {'bytes': 49903, 'sha256': 'b016654bcfd4e5af2f98ca2ed9a454b448593d7e695a96b51c64e5ab45a56c68', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/build.json'}, 'image': {'bytes': 14442496, 'sha256': 'aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/heptatorch'}, 'manifest': {'bytes': 6609, 'sha256': '8d263e03c241d21e0653b1fb243bd2cf92a3a77e6f3f5cbe5358d987189b5c6e', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/manifest.json'}, 'runtime': {'bytes': 12524923, 'sha256': 'd6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc', 'original_path': '/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native/runtime.hepta'}}, 'reference_source_root': '/var/tmp/HeptaTorch-root-mish-selu-f32-v1/frozen-v1/reference/source', 'history_derivation': {'before': {'bytes': 11975, 'sha256': '7f4f58a59c9725d37977ca8c7f84f5fa4b62b0a91eafa3ed80b30905c4cc9caf'}, 'after': {'bytes': 11945, 'sha256': 'e4be7802a23c546289eeb50ea997051e82566c7e28adcf9c25d39913fa3c2149'}, 'replacements': [['Recheck complete saved SiLU histories', 'Recheck complete saved activation histories', 1], ["assert manifest['schema']in('heptatorch.silu-f32.scientific-base.v1','heptatorch.silu-f32.scientific-records.v1')", "assert manifest['schema']=='heptatorch.activation-scientific-manifest.v1'", 1], ['heptatorch.silu-f32.', 'heptatorch.activation.', 2]]}}
PARENT_HANDOFF={"bytes":10656,"sha256":"1f1a17dec1edc89043ff336b0b03a5b2d361208d4d5291bd65f9021d04b347ad"}
READER_PIN={"bytes":40017,"sha256":"d55557374a2050007e55901309ccc8d0bbe51c4e01e33ee625fc81cf72c0e058"}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--joint-packet",type=Path);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=Path(__file__).resolve().parent;parent=(a.joint_packet if a.joint_packet else packet.parent/"abs_softplus_logsigmoid_joint_v1").resolve(strict=True)
 out=a.output.absolute();assert not out.is_relative_to(packet)and not out.is_relative_to(parent);out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 own=inspect_packet(packet);assert own["schema"]=="heptatorch.activation-public-inputs.v1";dependency=inspect_packet(parent,PARENT_INDEX,PARENT_TREE);assert len(dependency["files"])+1==885
 ph=json.loads(read(parent/"evidence/scientific-handoff.json",PARENT_HANDOFF)[0]);assert ph["private_sdk_included"]is False and ph["full_PyTorch_rewrite_complete"]is False and ph["source33_or_original35_or_default_promoted"]is False
 portable=ph["portable"]["joint"];checker=portable["reader"];assert {k:checker[k]for k in("bytes","sha256")}==READER_PIN
 terminals=[]
 terminals.append(execute(out,"joint-restore",[parent/"restore.py","--packet",parent,"--output",out/"joint-restore"],1200))
 terminals.append(execute(out,"restore",[packet/"restore.py","--packet",packet,"--joint-restore",out/"joint-restore","--output",out/"restore"],600))
 terminals.append(execute(out,"histories",[packet/"histories/recheck_histories.py","--restored",out/"restore/restored","--manifest",out/"restore/manifest.json","--runs",packet/"histories/history-plan.json","--offline",packet/"offline.py","--output",out/"histories"],600))
 def parent_original(source):
  assert Path(source).is_absolute();return out/"joint-restore/restored/originals"/source.lstrip("/")
 terminals.append(execute(out,"products",[packet/"offline.py","--sha256",checker["sha256"],parent_original(checker["path"]),"--output",out/"products","--image-sha256",SPEC["products"]["image"]["sha256"],"--identity-manifest",out/"joint-restore/product-identity-manifest.json","--historical-inputs",parent_original(portable["historical_inputs"]["path"])],300))
 restore=json.loads(read(out/"restore/report.json")[0]);history=json.loads(read(out/"histories/report.json")[0]);products=json.loads(read(out/"products/report.json")[0])
 assert restore["status"]=="PASS_COMPLETE_ORIGINAL_ACTIVATION_FILES_AND_INVENTORY_INVERSE"and restore["scope"]==SPEC["scope"]
 assert(restore["files"],restore["scientific_bytes"],restore["auxiliary_files"])==(SPEC["files"],SPEC["scientific_bytes"],SPEC["auxiliary_files"])
 assert restore["all_bytes_and_modes_verified"]and restore["all_current_nine_physical_fields_unchanged"]and restore["complete_original_inventory_inverse"]
 sci=SPEC["scientific"];assert history["status"]=="PASS_ALL_FROZEN_HISTORY_WIRE_AND_ORIGINAL_COMPARISONS"
 assert(history["run_count"],history["replayed_cases"],history["replayed_sessions"],history["replayed_frames"])==(1,sci["cases"],sci["sessions"],sci["frames"])
 assert history["profile_whole_byte_inverses"]==1 and history["controls"]==[]and history["control_checks"]==0 and history["historical_failures_preserved"]
 hr=history["runs"][0];assert hr["cases"]==hr["semantic_passed"]==sci["cases"]and hr["acceptance_coverage_claimed"]and hr["same_original_observer_plan_reference_comparer"]and hr["all_original_comparison_differences_exactly_preserved"]
 assert products["status"]=="PASS_PORTABLE_INDEPENDENT_ABS_SOFTPLUS_JOINT_SOURCE_AND_66_COLD_PRODUCTS"
 assert(products["input_count"],products["cold_inputs"],products["cold_processes"],products["complete_products"])==(266,37,32,66)
 assert products["image"]=={k:SPEC["products"]["image"][k]for k in("bytes","sha256")}and products["functions"]==3847 and len(products["limits"])==14 and products["external_calls"]==32707 and products["headroom"]==61
 assert products["complete_runtime_manifest_31_unit_inverse"]and products["original_input_closure_complete"]and products["all_inputs_nine_physical_fields_unchanged"]and products["historical_identity_separate_from_current"]and products["compiler_native_Torch_executed"]is False
 manifest=json.loads(read(out/"restore/manifest.json",SPEC["manifest"])[0]);rows={r["source"]:r for r in manifest["files"]};assert len(rows)==SPEC["files"]
 restored=out/"restore/restored"
 def original(source,want=None):
  r=rows[source];p=restored/safe(r["path"]);raw,_=read(p,r)
  if want is not None:assert pin(raw)=={k:want[k]for k in("bytes","sha256")}
  return p
 handoff=json.loads(read(out/"restore/auxiliary/metadata/handoff.json",SPEC["handoff"])[0]);assert handoff["scientific"]==sci and handoff["whole_pytorch_rewrite_complete"]is False and handoff["source33_original35_default_promoted"]is False
 assert handoff["native_functions_added_or_changed"]==0 and handoff["setup_history_retained"]and handoff["saved_replay_is_not_new_numeric_coverage"]
 profile=json.loads(original(SPEC["profile"]["path"],SPEC["profile"]).read_bytes());derive=json.loads(original(SPEC["derivation"]["path"],SPEC["derivation"]).read_bytes())["derivation"]
 before_want=derive["parent_profile"];before=json.loads(original(before_want["path"],before_want).read_bytes())
 assert len(profile["modules"])==len(before["modules"])==12 and profile["modules"]==derive["after_modules"]and before["modules"]==derive["before_modules"]
 assert derive["native_products_byte_identical"]and derive["native_functions_changed"]==derive["new_native_functions"]==0 and derive["old_prefixes_exact"]and derive["unchanged_module_count"]==10 and derive["inplace_true_qualified"]is False
 frontends={Path(r["path"]).name:r for r in handoff["frontends"]};assert len(frontends)==12;appended={};unchanged=[]
 for name,want in profile["modules"].items():
  old=original(before["bindings"]+"/"+name,before["modules"][name]).read_bytes();new=original(profile["bindings"]+"/"+name,want).read_bytes();f=frontends[name]
  assert pin(new)=={k:f[k]for k in("bytes","sha256")}and git_blob(new)==f["sha"]and pin(old)=={k:f["old_pin"][k]for k in("bytes","sha256")}
  if f["append_bytes"]:
   n=f["append_bytes"];assert new==old+new[-n:]and new[:-n]==old and n==derive["appended_bytes"][name];appended[name]=n
  else:assert old==new;unchanged.append(name)
 assert appended==SPEC["append_bytes"]and len(unchanged)==10
 for key,want in SPEC["products"].items():
  now=profile["products"][key];assert {k:now[k]for k in("bytes","sha256")}=={k:want[k]for k in("bytes","sha256")}
  assert original(now["path"],now).read_bytes()==read(parent_original(want["original_path"]),want)[0]
  assert {k:before["products"][key][k]for k in("bytes","sha256")}=={k:want[k]for k in("bytes","sha256")}
 frozen=json.loads(original(SPEC["freeze"]["path"],SPEC["freeze"]).read_bytes());assert frozen["cases"]==sci["cases"]and frozen["status"]=="FROZEN_BEFORE_REFERENCE_AND_CANDIDATE"
 for name,want in frozen["files"].items():
  if name.startswith("source/"):original(want["path"],want)
  elif name.startswith("reference/source/"):original(SPEC["reference_source_root"]+"/"+name[len("reference/source/"):],want)
  else:raise AssertionError(name)
 original_comparison=original(handoff["strict_report"]["path"],handoff["strict_report"]).read_bytes();actual_comparison=read(out/"histories/qualified-compare/report.json")[0]
 assert actual_comparison==original_comparison;comparison=json.loads(actual_comparison);assert(comparison["cases"],comparison["passed"],comparison["compared_fields"],comparison["failed_ids"])==(sci["cases"],sci["cases"],sci["compared_fields"],[])
 old_reader=read(packet/"histories/derivation/before.py",SPEC["history_derivation"]["before"])[0];new_reader=read(packet/"histories/recheck_histories.py",SPEC["history_derivation"]["after"])[0]
 changed=old_reader
 for old,new,count in SPEC["history_derivation"]["replacements"]:
  assert changed.count(old.encode())==count;changed=changed.replace(old.encode(),new.encode())
 assert changed==new_reader
 identities=json.loads(read(out/"restore/current-identities.json",restore["current_identities"])[0])
 for values,base in((identities["files"],restored),(identities["auxiliary"],out/"restore/auxiliary")):
  for r in values:assert read(base/safe(r["path"]),r)[1]==r["physical"]
 for r in identities["shared_atoms"].values():assert read(Path(r["path"]),r)[1]==r["physical"]
 recheck_packet(packet,own);recheck_packet(parent,dependency);save(out/"packet-inputs-before-after.json",{"own":own["files"],"parent":dependency["files"],"all_bytes_and_nine_physical_fields_unchanged":True})
 report={"schema":"heptatorch.activation-complete-public-entry.v1","status":"PASS_COMPLETE_FIXED_ACTIVATION_ORIGINALS_AND_FROZEN_WIRE","scope":SPEC["scope"],"scientific_files":SPEC["files"],"scientific_bytes":SPEC["scientific_bytes"],"qualified":sci,"shared_parent_namespace":PARENT_TREE,"shared_dependency_is_not_new_coverage":True,"packet_namespace_tree":own["tree"],"packet_files_verified":len(own["files"])+1,"shared_packet_files_verified":885,"native_product_input_closure":266,"complete_native_products":66,"units":31,"cold_processes":32,"limits_unchanged":14,"native_bytes_unchanged":True,"frontend_append_bytes":appended,"unchanged_frontend_modules":10,"all_original_observers_plans_references_comparers_and_setup_records_preserved":True,"reference_source_paths_bound_to_original_complete_byte_pins":True,"all_current_input_bytes_and_nine_physical_fields_unchanged":True,"historical_physical_identities_separate_from_current":True,"inplace_true_qualified":False,"other_dtypes_qualified":False,"new_native_Torch_compiler_execution":False,"full_PyTorch_rewrite_complete":False,"all17_full_contract_gates_remain_open":True,"source33_original35_default_promoted":False,"private_operator_SDK_excluded":True,"restore_report":pin((out/"restore/report.json").read_bytes()),"history_report":pin((out/"histories/report.json").read_bytes()),"product_report":pin((out/"products/report.json").read_bytes()),"terminals":terminals,"seconds":time.monotonic()-started}
 save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

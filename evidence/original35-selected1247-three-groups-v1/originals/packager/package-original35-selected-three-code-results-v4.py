#!/usr/bin/env python3
"""Package selected exact1247 continuation sources/results without any rerun."""
import hashlib,json,runpy,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";N=B/"original35-exact1247-three-source-domain-repair-v1"
Q=N/"selected-continuation-source-v1";O=N/"selected-continuation-execution-v1"
LIB=C/"selected-code-result-packet-library-v1.py"
assert hashlib.sha256(LIB.read_bytes()).hexdigest()=="3f8cdda3971dff71adabbcff7814a3afc7b799188ab2578955792e879c6b8ba6"
m=runpy.run_path(str(LIB));Packet=m["Packet"];raw=m["raw"];sha=m["sha"];need=m["need"];js=m["js"]
P="tools/current_runtime/original35_selected1247_continuation_v1";E="evidence/original35-selected1247-three-groups-v1"
retirement_path=C/"original35-selected-packet-dc23-formal-retirement-v1.json"
retirement_bytes=retirement_path.read_bytes();need(sha(retirement_bytes)=="5d9db00b500b03bdefae154d84f563a9f1b4fc282814ec8befc9073b69e9c158","actual complete retirement record")
retired=json.loads(json.loads(retirement_bytes)["retirement_raw"])
need(retired["job_id"]=="1a269924b60-10ced-dc23"and retired["request_digest"]=="b76e49deca87273a7fe32341db5c03b799779d9d0cb22ac33d03964671417f85","original launch identity")
need(retired["future_original_launch_fenced"]and retired["retirement_publication_confirmed"]and retired["historical_execution_outcome"]=="unknown","formal future fence with history unchanged")
need(not (B/"publication-original35-selected1247-three-groups-v1").exists(),"original unknown output directory remains absent")
packet=Packet(B/"publication-original35-selected1247-three-groups-v4",P,E,"Exact1247 original76, sum32 and resource7 selected continuation")
cb,_=raw(Q/"source-contract.json");need(sha(cb)=="13303f8a4e507dc17396f459e67604c9cadfb46200c2035765321dfed3dde51b","selected contract")
c=json.loads(cb);local=dict(c["local_inputs"]);local["source-contract.json"]=dict(bytes=len(cb),sha256=sha(cb))
need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(local)and len(local)==21,"complete21 source census")
for rel,row in sorted(local.items()):packet.add(Q/rel,"production/"+rel,row,P+"/"+rel)
added=set();large_external=[]
def evidence(p,label=None,pin=None,required=False):
 p=Path(p);key=str(p)
 if key in added:return
 size=p.stat().st_size
 if size>8*1024*1024 and not required:
  packet.external_file(p,pin,"large original report/input retained externally; no massive archive regenerated");large_external.append(key);added.add(key);return
 data,_=raw(p)
 if pin:need(len(data)==pin["bytes"]and sha(data)==pin["sha256"],"complete pinned evidence "+key)
 if label is None:label=p.relative_to(B).as_posix()
 pub=None
 if len(data)<=262144:
  try:data.decode("utf-8");pub=E+"/originals/"+label
  except UnicodeDecodeError:pass
 packet.add(p,"evidence/"+label,pin,pub);added.add(key)
def tree(root,label):
 root=Path(root);need(root.is_dir(),"frozen evidence directory "+str(root))
 for p in sorted(root.rglob("*")):
  if p.is_file():evidence(p,label+"/"+p.relative_to(root).as_posix())
for path,row in sorted(c["external_inputs"].items()):evidence(path,pin=row)
for name in("post-failure-legacy-source-v1","post-failure-resource-source-recovery-v1",
 "selected-continuation-installation-v1","selected-continuation-preflight-v1",
 "selected-continuation-input-inspection-v1","selected-continuation-input-inspection-v2",
 "resource-source-cca7-readonly-absence-v1"):
 tree(N/name,name)
for name in("post-failure-legacy-source-v1","post-failure-resource-source-recovery-v1"):
 root=N/name;d=json.loads((root/"derivation.json").read_bytes())
 for rel,row in d["files"].items():
  old=Path(row.get("original_path",row.get("origin")));new=root/rel
  ob,_=raw(old);nb,_=raw(new)
  need(sha(ob)==row["original_sha256"]and sha(nb)==row.get("derived_sha256",row.get("sha256")),"complete before/after pins")
  value=ob.decode()
  for edit in row["edits"]:
   need(value.count(edit["before"])==edit["count"],"source forward multiplicity")
   value=value.replace(edit["before"],edit["after"])
  need(value.encode()==nb,"whole source forward")
  for edit in reversed(row["edits"]):
   need(value.count(edit["after"])==edit["count"],"source inverse multiplicity")
   value=value.replace(edit["after"],edit["before"])
  need(value.encode()==ob,"whole source inverse")
  evidence(old,"before/"+name+"/"+rel);evidence(new)
 rp=json.loads((root/"report.json").read_bytes())
 for path,row in rp.get("inputs",{}).items():evidence(path,pin=row)
 authority=json.loads((root/"actual-authority-raw-v1.json").read_bytes())
 request=authority.get("request",authority.get("launch_args"))
 if request:
  for arg in request.get("args",[]):
   if arg.startswith(str(C)+"/")and Path(arg).is_file():evidence(arg)
# Complete preparation/controller versions and their inverses remain explicit.
prefixes=("prepare-original35-bcb6-legacy-identity-repair-v1",
 "prepare-original35-bcb6-resource-domain-source-v2","prepare-original35-bcb6-resource-domain-source-recovery-v1",
 "prepare-original35-selected-three-v1","launch-original35-selected-three-native-v1-intent")
for prefix in prefixes:
 found=list(C.glob(prefix+"*"));need(bool(found),"known controller family "+prefix)
 for p in sorted(found):
  if p.is_file():evidence(p)
for p in(LIB,Path(__file__),C/"package-original35-selected-three-code-results-v1.py",C/"package-original35-selected-three-code-results-v2.py",C/"package-original35-selected-three-code-results-v2-derivation.json",C/"package-original35-selected-three-code-results-v3-derivation.json",C/"original35-selected-packet-dc51-actual-failure-v1.json",C/"package-original35-selected-three-code-results-v3.py",C/"package-original35-selected-three-code-results-v4-derivation.json",C/"original35-selected-packet-dc7f-actual-failure-v1.json",retirement_path):evidence(p,"packager/"+p.name)
report_b,_=raw(O/"report.json");need(sha(report_b)=="1cf99b0fbb25e564a2eddcb64d94471144190daf78739a32f6a10140009e3ef2","whole843516 actual master report")
report=json.loads(report_b);need(report["status"]=="PASS_SELECTED_ORIGINAL76_SUM32_AND_RESOURCE7_CONTINUATION"and not report["failures"],"actual selected success")
need([row["cases"]for row in report["rows"]]==[76,32,7]and all(row["status"]=="PASS"for row in report["rows"]),"original selected denominators")
need(report["newly_executed_cases"]==112 and report["previous_resource_cases_read_back"]==3 and report["selected_cases_qualified"]==115,"new/old selected accounting")
for field in("old32_reexecuted","old206_reexecuted","F64_reexecuted","old_r3_reexecuted","historical_failures_rewritten","all35_single_execution_claimed"):
 need(report[field]is False,"historical boundaries "+field)
need(report["old32_completed_cases"]==16250 and report["composite_case_denominator"]==16365 and report["all_inputs_unchanged"],"full old bound history")
evidence(O/"report.json","actual/report.json",dict(bytes=843516,sha256=sha(report_b)),True)
evidence(O/"actual-authority-raw-v1.json","actual/actual-authority-raw-v1.json",dict(bytes=17703,sha256="11d8ba339c41e6ddd1fc841339da9c7e1109f577c6c754da48c72d4d21d3ab53"))
for row in report["rows"]:
 r=row["actual_report"];evidence(r["path"],"actual/"+Path(r["path"]).relative_to(O).as_posix(),r,False)
for p in sorted(O.rglob("*")):
 if not p.is_file():continue
 rel=p.relative_to(O)
 if len(rel.parts)==1 or p.name in("report.json","source-bindings.json","actual-public-saved-domain-observations.json")or p.suffix in(".stdout",".stderr"):
  evidence(p,"actual/"+rel.as_posix())
# Capture both complete sets of actual dynamic resource source inverses.
inverse_count=0
for suite in("r4","backward"):
 root=O/"resource-new4"/suite
 sb=root/"adaptation/source-bindings.json";proof=json.loads(sb.read_bytes())
 for row in proof["edits"]:
  old=Path(row["original_path"]);new=root/"adaptation"/row["derived_path"]
  ob,_=raw(old);nb,_=raw(new)
  need(sha(ob)==row["original_sha256"]and sha(nb)==row["derived_sha256"],"actual resource original/derived bytes")
  value=ob
  for edit in row["edits"]:
   before=bytes.fromhex(edit["before_hex"]);after=bytes.fromhex(edit["after_hex"])
   need(value.count(before)==edit["count"],"actual resource forward multiplicity");value=value.replace(before,after)
  need(value==nb,"actual resource complete forward")
  for edit in reversed(row["edits"]):
   before=bytes.fromhex(edit["before_hex"]);after=bytes.fromhex(edit["after_hex"])
   need(value.count(after)==edit["count"],"actual resource inverse multiplicity");value=value.replace(after,before)
  need(value==ob,"actual resource complete inverse");inverse_count+=1
  evidence(old,"actual-resource-origins/"+suite+"/"+row["derived_path"]);evidence(new,"actual/resource-new4/"+suite+"/adaptation/"+row["derived_path"])
# Prior complete FAILED terminal remains independent; no reclassification.
prior=B/"exact1247-original35-wrapped-dispatch-continuation-v2/actual-terminal-and-output-raw-v1.json"
evidence(prior,"history/b57a-actual-terminal-and-output-raw-v1.json",dict(bytes=46480,sha256="fa279067eaf921ec98c076f0a6454ee5ca8475d59db8c5623c4b48dd1b7bfce8"))
packet.text("external-evidence-boundary.json",js(dict(schema="heptatorch.original35.selected-external-boundary.v1",
 actual_root=str(O),actual_report_sha256=sha(report_b),complete_master_inputs_index_in_selected_archive="evidence/actual/report.json",
 raw_native_frames_owners_and_transport_not_archived=True,previous32_complete_report=c["old_qualification"],
 previous32_report_sha256=c["old_qualification_sha256"],large_selected_dependency_paths=large_external,
 original_case_reports_complete=False,large_original_case_reports_fixed_external=True,newly_executed_cases=112,previous_resource_cases_replayed_from_records=3)))
readme="""# Exact1247 selected continuation: original76, Sum32 and resource7

Job1a2695dcd49-10ced-d759 completed the three previously failing groups on the same exact1247 source241f48b0 and ELFf5a14acf. All76 legacy cases and32 Sum32 cases passed. Four resource cases were newly executed; three previously passing r3 cases were read back using the original resource7 checker. The full selected denominator is115, with112 newly executed cases. The32 earlier completed groups remain16250 immutable actual cases, giving16365 composite cases across this explicit history.

This is not a new single execution of all35 groups. The earlier32 groups, original206 preparation, mandatoryF64 gates and prior3 resource executions were not rerun. The original b57a/bcb6 failures and the cca7 unknown outcome plus formal retirement remain unchanged.

The package contains the complete21-file continuation, all four legacy and four resource source before/after files and exact inverses, selected preparation/controller versions, c891/cfaf SOURCE evidence, the full843516-byte master result, complete original76 and resource7 reports, raw H authority, and actual dynamic resource program inverses. The whole35.5MB Sum32 report remains external with its complete byte count and SHA256, and is also preserved in the already restored v3 selected CAS archive. The v3 packaging failure at the16MiB inline-tree bound is retained; no numerical gate changed. Both fixed legacy reference archive dependencies selected by the source contract are included.

The selected archive is restored and every selected original byte and POSIX mode is compared with its frozen live source. All original numeric/resource/Owner assertions and budgets remain unchanged. Full raw frames, Owner snapshots and large prior whole-suite evidence remain external, with their existing complete report identities retained; this code/results increment is not a complete offline archive of all runtime evidence. No native, Torch, original SOURCE gate, old206 or F64 execution is performed during packaging.
"""
summary=dict(status=report["status"],actual_job_id="1a2695dcd49-10ced-d759",source_sha256=report["source_sha256"],
 native_sha256=report["native_sha256"],build_sha256=report["actual_build_sha256"],newly_executed_cases=112,
 selected_cases=115,prior32_cases=16250,composite_cases=16365,source_files=21,
 complete_eight_before_after_inverses=True,actual_resource_dynamic_inverses=inverse_count,
 previous_failures_preserved=True,full_raw_execution_archive_included=False)
packet.finish(readme,summary)

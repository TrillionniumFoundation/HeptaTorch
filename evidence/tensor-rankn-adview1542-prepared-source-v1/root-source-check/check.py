#!/usr/bin/env python3
"""Read-only root review of retained complete source and original local reports."""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent
obj=json.loads((HERE/"input.json").read_text())
def need(v,m):
 if not v:raise AssertionError(m)
def pin(t):
 b=t.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def checked(row):
 for k,v in pin(row["text"]).items():need(row[k]==v,"whole "+k)
 return row["text"]
def forward(s,edits):
 for e in edits:
  need(s.count(e["before"])==1,"unique edit");s=s.replace(e["before"],e["after"],1)
 return s
def inverse(s,edits):
 for e in reversed(edits):
  need(s.count(e["after"])==1,"unique inverse");s=s.replace(e["after"],e["before"],1)
 return s
st=obj["stage"];files=st["source_files"];inline=st["inline_files"];copies=st["copy_files"]
need(len(files)==169 and len(inline)==72 and len(copies)==97 and set(files)==set(inline)|set(copies)and not(set(inline)&set(copies)),"whole169")
for path,row in inline.items():checked(row);need({k:row[k]for k in files[path]}==files[path],"inline manifest")
for path,row in copies.items():need({k:row[k]for k in files[path]}==files[path],"copy manifest")
need(obj["root_copy_proof"]["all97_match_prior_root_checked_complete_sources"]and obj["root_frozen_proof"]["unchanged46_previously_root_reviewed_and_published"],"independent root source identities")
for path in files:need(not path.startswith("/")and".."not in Path(path).parts and Path(path).as_posix()==path and files[path]["mode"]==420,"local path and mode")
project=inline["project.py"]["text"];controls=inline["source_controls.py"]["text"];cfg=json.loads(inline["composition.json"]["text"]);contract=json.loads(inline["source-contract.json"]["text"])
parsed=ast.parse(project);assign=next(n for n in parsed.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="CONFIG")
need(ast.literal_eval(assign.value)==cfg,"entire project literal")
need(set(contract["local_inputs"])==set(contract["local_modes"])==set(files)-{"source-contract.json"},"whole168 contract")
for n,d in contract["local_inputs"].items():need(d==files[n]["sha256"]and contract["local_modes"][n]==files[n]["mode"],"contract source")
need(contract["source_sha256"]==cfg["candidate"]["sha256"]and contract["parent_source_sha256"]==cfg["parent"]["sha256"]and contract["functions"]==1542 and contract["parent_functions"]==1524 and contract["unchanged_parent_functions"]==1514,"candidate counts")
need(contract["changed_parent_functions"]==cfg["changed"]and contract["added_functions"]==cfg["added"]and len(cfg["changed"])==10 and len(cfg["added"])==18,"all28 function names")
parent=obj["parent_project"];pt=ast.parse(parent);pl=parent.splitlines(keepends=True);helpers=[]
for name in ["need","sha","read","functions","module","git"]:
 pn=next(n for n in pt.body if isinstance(n,ast.FunctionDef)and n.name==name);cn=next(n for n in parsed.body if isinstance(n,ast.FunctionDef)and n.name==name)
 need(ast.get_source_segment(parent,pn)==ast.get_source_segment(project,cn),"entire original helper "+name);helpers.append("".join(pl[pn.lineno-1:pn.end_lineno]))
rec=obj["recovery"];bd=rec["whole_derivations"]["bounded"];pb=rec["whole_derivations"]["parent_binding"];raw=rec["raw_sources"]
bounded=forward(raw["initial_project_template"],bd["project_edits"])
need(bounded==pb["project"]["before"]["text"]and inverse(bounded,bd["project_edits"])==raw["initial_project_template"],"full bounded extraction inverse")
bc=forward(raw["initial_controls_template"],[bd["controls_edit"]])
need(bc==pb["controls"]["before"]["text"]and inverse(bc,[bd["controls_edit"]])==raw["initial_controls_template"],"same28 predicates")
for role in ["project","controls"]:
 row=pb[role];checked(row["before"]);checked(row["after"])
 need(forward(row["before"]["text"],row["edits"])==row["after"]["text"]and inverse(row["after"]["text"],row["edits"])==row["before"]["text"],"whole final template inverse")
template=pb["project"]["after"]["text"]
need(template==raw["bounded_project_template"]and pb["controls"]["after"]["text"]==raw["bounded_controls_template"]==controls,"final template provenance")
need(template.replace("__CONFIG__",ast.get_source_segment(project,assign.value)).replace("__PARENT_HELPERS__","\n".join(helpers))==project,"entire final assembled project")
actual={f["path"]:f["text"]for f in obj["parent_physical"]};matched=0
for name,row in inline.items():
 if name.startswith("history/actual1584f/"):
  role=name[len("history/actual1584f/"):]
  if role=="authority.json":expected=obj["parent_authority"]
  elif role=="root-closure.json":expected=obj["parent_root"]
  else:
   matches=[t for path,t in actual.items()if path.endswith("/"+role)];need(len(matches)==1,"one physical source role");expected=matches[0]
  need(row["text"]==expected,"exact earlier root physical source "+role);matched+=1
need(matched==13,"all13 actual parent records")
for name,text in obj["parent_tools"].items():need(inline["history/parent-tools/"+name]["text"]==text,"whole build support")
authority=json.loads(obj["parent_authority"]);need(inline["history/parent-tools/source-controller.py"]["text"]==authority["request"]["args"][4],"whole actual SOURCE controller")
d=json.loads(inline["history/parent-tools/source-controller-derivation.json"]["text"])
need(d["before_text"]==inline["history/parent-tools/source-controller-origin.py"]["text"]and d["after_text"]==authority["request"]["args"][4],"retained controller endpoints")
need(forward(d["before_text"],d["edits"])==d["after_text"]and inverse(d["after_text"],d["edits"])==d["before_text"],"whole retained controller inverse")
reports=obj["reports"]["files"];need(len(reports)==8,"eight complete result bodies")
for row in reports.values():checked(row)
j=lambda n:json.loads(reports[n]["text"])
need(j("package-manifest.json")==files,"whole observed169 output manifest")
report=j("report.json");original=obj["original_local"];need(pin(obj["actual_assembler"])==original["assembler"],"original assembler")
need(original["first"]["session_id"]==26024 and original["polls"][-1]["exit_code"]==0 and original["polls"][-1]["chunk_id"]=="408289","original local terminal")
stdout=original["first"]["output"]+"".join(p["output"]for p in original["polls"])
need(json.loads(stdout)==report,"whole original stdout JSON")
need(report["package_files"]==169 and report["final_all_inputs_unchanged"]and report["prior_local_exit137_preserved"],"all final physical inputs and failed run")
need(report["source"]==cfg["candidate"]and report["source_contract"]==pin(inline["source-contract.json"]["text"])and report["source_template"]==pin(template),"original exact source result")
part=j("partition/partition.json");manifest=j("partition/manifest.json")
need(len(manifest["units"])==30 and len({u["name"]for u in manifest["units"]})==30 and len({u["path"]for u in manifest["units"]})==30,"30 distinct computed units")
need(part["summary"]==report["partition_summary"]and part["limits"]==report["limits"]==json.loads(inline["history/actual1584f/source-build-contract.json"]["text"])["limits"],"whole partition and unchanged limits")
proof=j("source-proof.json")
need(proof["functions"]==1542 and proof["unchanged_parent_functions"]==1514 and proof["complete_parent_inverse"]and proof["complete_function_order_retained"]and proof["external_call_sites_unchanged"]==57,"complete source inverse")
need(proof["parent_actual_SOURCE"]==report["parent_actual"]and len(proof["inputs"])==169,"actual parent and complete input proof")
prefix=next(p[:-len("composition.json")]for p in proof["inputs"]if p.endswith("/source-package-final-v1/composition.json"))
for p,r in proof["inputs"].items():
 need(p.startswith(prefix),"one source package");n=p[len(prefix):];need(n in files and r["bytes"]==files[n]["bytes"]and r["sha256"]==files[n]["sha256"],"all169 actual source entries")
typed=j("typed-ssa28.json")
need(reports["typed-ssa28.json"]["text"]==inline["frozen1542/local-typed-ssa-draft-v2-result.json"]["text"],"entire same28 SSA")
need({r["name"]for r in typed["checked_bodies"]}==set(cfg["changed"]+cfg["added"])and len(typed["checked_bodies"])==28,"all28 checked functions")
for row in typed["checked_bodies"]:
 name=row["name"];path="frozen1542/source-draft-v2/"+name+(".after.hepta"if name in cfg["changed"]else".hepta")
 need(row["bytes"]==files[path]["bytes"]and row["sha256"]==files[path]["sha256"]and all(row[k]for k in ["all_local_uses_defined","effects_preserved","whole_call_arguments_and_results_equal"]),"whole typed function")
ids=j("source-identities.json")
need(ids["source_variants"]==len(ids["controls"])==28 and ids["source_identity_refusals"]==56 and ids["captured_positive_checks"]==2 and ids["final_full_physical_recheck_required"],"complete identity counts")
expected={"restore-parent-body:"+n for n in cfg["changed"]}|{"omit-new-body:"+n for n in cfg["added"]}
need({r["label"]for r in ids["controls"]}==expected and len({r["sha256"]for r in ids["controls"]})==28,"all distinct28 identities")
for row in ids["controls"]:need({r["checker"]for r in row["refusals"]}=={"verify_captured","recover_captured"}and len(row["refusals"])==2,"all56 refusal records")
for k in ["remote_SOURCE_executed","compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted"]:need(report[k]is False,"local source-only "+k)
result=dict(schema="heptatorch.root169-source-and-local-original-record-review.v1",status="PASS_COMPLETE_PREPARED_SOURCE_AND_ORIGINAL_LOCAL_REPORTS_ONLY",source=cfg["candidate"],whole_source_members=169,full_inline_bodies=72,prior_root_verified_exact_copy_members=97,previously_published_frozen_members=46,full_actual_parent_records=13,unchanged_parent_helpers=6,complete_template_forward_inverse=True,original_local_exit=0,original_terminal_chunk="408289",local_source_report_SHA256=reports["report.json"]["sha256"],original_local_seconds=report["seconds"],original_local_peak_RSS_KiB=report["local_peak_rss_kib"],computed_partition_units=30,typed_SSA_bodies=28,identity_variants=28,identity_refusals=56,captured_positive_checks=2,original_final_all_inputs_unchanged=True,root_execution="read-only metadata/AST/full-text correspondence; no source checker, assembler, compiler, HIA or Torch execution",remote_SOURCE_executed=False,native_qualified=False)
text=json.dumps(result,sort_keys=True,indent=2)+"\n";(HERE/"root-result.json").write_text(text);print(text,end="")

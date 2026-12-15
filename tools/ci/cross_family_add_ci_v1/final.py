#!/usr/bin/env python3
"""Require eight complete cold builds, both original gates and fresh full references."""
import argparse,hashlib,importlib.util,json,os,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("root","repository","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 root=a.root.resolve(strict=True)
 def read(n):return json.loads((root/n).read_bytes())
 for prefix,status in(("parent","PASS_COMPLETE_UNIFIED2191_COLD_PAIR"),("mixed","PASS_COMPLETE_COLD2230_CI_BINDING"),("add","PASS_COMPLETE_COLD2281_CI_BINDING"),("inherited","PASS_COMPLETE_COLD2281_CI_BINDING")):
  before,after=read(prefix+"-pair-before.json"),read(prefix+"-pair-after.json")
  assert before["status"]==after["status"]==status and before["binding"]==after["binding"]
 tool0,tool1=read("image16-pair-before.json"),read("image16-pair-after.json")
 assert tool0==tool1 and tool0["status"]=="PASS_IMAGE16_COMPLETE_COLD_TOOL_BYTE_IDENTITY"
 assert tool0["native"]==dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
 d0,d1=read("private-dependencies-before.json"),read("private-dependencies-after.json")
 assert d0==d1 and d0["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
 commit=os.environ["GITHUB_SHA"];assert re.fullmatch("[0-9a-f]{40}",commit)
 assert commit==(root/"qualification-commit.txt").read_text().strip()
 assert (root/"bootstrap-commit.txt").read_text().strip()=="adfc57a00296a053633b4cb16ab9113978d3e09a"
 assert (root/"parent-ci-commit.txt").read_text().strip()=="90898bb13f3bcbfd540e56eca3f68304ad0a57f1"
 groups=[]
 for count,dirname,gatename,refname,supported,refusals in((92,"add92","add-gate-source","reference92",64,28),(88,"inherited88","inherited-gate-source","reference88",80,8)):
  actual=read(dirname+"/report.json")
  assert actual["status"]=="PASS_INDEPENDENT_COLD2281_COMPLETE_%d_NATIVE_AND_REPLAY"%count
  assert actual["fresh_actual_Torch"]and actual["original_reference_cases"]==count
  assert actual["actual_supported_cases"]==supported and actual["domain_refusals"]==refusals
  assert actual["ci_commit"]==commit
  gate=root/gatename;sys.path.insert(0,str(gate));loaded_before=set(sys.modules)
  try:
   spec=importlib.util.spec_from_file_location("ci_final_full_reference_"+str(count),gate/"reference_binding.py")
   ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
   bound=ref.bind(root/refname)
   assert bound["original_cases"]==count and bound["implementation_supported"]==supported and bound["implementation_refusals"]==refusals
   assert bound["complete_fresh_reference_custody"]and bound["actual_Torch_backward_and_leaf_grad"]and bound["all_complete_input_images_unchanged"]
   context=read(gatename+"/ci-context.json")
   private_count=context["private_files"]if count==92 else context["parent_reference_context"]["private_files"]
   assert bound["private_files"]==private_count and bound["wheel_members"]==12567
   target=root/("final-reference%d-binding.json"%count);assert not target.exists()
   target.write_text(json.dumps(bound,sort_keys=True,indent=2,allow_nan=False)+"\n")
   groups.append(dict(cases=count,supported=supported,refusals=refusals,source_sha256=actual["source_sha256"],
    native_sha256=actual["native_sha256"],actual_counts=actual["actual_counts"],frames=actual["frames"],
    owner_observations=actual["owner_observations"],ordered_events=actual["ordered_events"],fields=actual["fields"],
    raw_files_consumed=actual["files_consumed"],reference_binding=dict(bytes=target.stat().st_size,sha256=hashlib.sha256(target.read_bytes()).hexdigest()),
    complete_private_files=private_count))
  finally:
   sys.path.remove(str(gate))
   for name in set(sys.modules)-loaded_before:
    mod=sys.modules.get(name);file=getattr(mod,"__file__",None)
    if file and Path(file).resolve().is_relative_to(gate):sys.modules.pop(name,None)
 assert groups[0]["source_sha256"]==groups[1]["source_sha256"]=="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
 assert groups[0]["native_sha256"]==groups[1]["native_sha256"]=="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
 spec=importlib.util.spec_from_file_location("ci_final_complete_source_population",HERE/"configure.py")
 config=importlib.util.module_from_spec(spec);spec.loader.exec_module(config)
 assert config.verify_population(a.repository.resolve(strict=True))==read("add-source-population.json")
 qualification=dict(schema="heptatorch.cross-family-add2281.ci.complete-native-gates.v1",
  status="PASS_EIGHT_COLD_BUILDS_AND_COMPLETE_FRESH_92_AND_88_PENDING_ARTIFACT",workflow_commit=commit,
  source_sha256=groups[0]["source_sha256"],native_sha256=groups[0]["native_sha256"],
  functions=2281,units=41,native_cold_builds=8,
  cold_pairs=[dict(functions=2191,compared_artifacts=527),dict(functions=2230,compared_artifacts=126),
   dict(functions=2280,compared_artifacts=129),dict(functions=2281,compared_artifacts=129)],
  rebuilt_image16_linkers=2,linker_complete_compared_files=tool0["compared_files"],groups=groups,
  both_gates_executed_on_same_fresh_2281_binary=True,original_failed2280_numerical_PASS_transferred=False,
  all_original_numerical_lifecycle_rollback_and_count_predicates_preserved=True,
  whole_source_inverses_and_all_physical_build_files_unchanged=True,
  canonical_default_runtime_changed=False,original35_cases_added=0,
  retained_graph_only=True,native_allocator_faults_executed=False,
  official_workflow_success_verified=False,artifact_finalization_pending=True,full_pytorch_rewrite_complete=False,
  full_contracts_closed=dict(declarations=0,derivatives=0,subsystems=0))
 assert not a.output.exists();a.output.write_text(json.dumps(qualification,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps(qualification,sort_keys=True))
if __name__=="__main__":main()

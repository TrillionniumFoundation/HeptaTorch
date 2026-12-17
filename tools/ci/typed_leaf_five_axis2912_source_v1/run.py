#!/usr/bin/env python3
"""Generate and verify the independent five-axis candidate; execute no ELF or Torch."""
import argparse,ast,hashlib,importlib.util,json,re,shutil,sys,traceback
from pathlib import Path,PurePosixPath
ROOT_MODULE="tools/ci/typed_leaf_four_axis2904_v1/run.py"
COLD_MODULE="tools/ci/typed_leaf_four_axis2904_v1/cold.py"
OLD_CHECKER="tools/ci/typed_leaf_four_axis2904_v1/source_admission.py"
PRODUCTION="tools/current_runtime/typed_leaf_five_axis2904_v1"
FIXTURE="tests/typed_leaf_five_active4_v1"
CONTROLS="tests/typed_leaf_five_axis2904_v1/source-controls.py"
CI="tools/ci/typed_leaf_five_axis2912_source_v1"
SOURCE2904=dict(bytes=9536677,sha256="07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6")
def need(ok,message):
 if not ok:raise AssertionError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pin(path):
 path=Path(path);before=path.stat()
 with path.open("rb")as f:answer=dict(bytes=before.st_size,sha256=hashlib.file_digest(f,"sha256").hexdigest())
 after=path.stat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_mode)==
      (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_mode),"entire immutable read "+str(path))
 return answer
def save(path,value):
 with path.open("x")as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def load(repo,name,pins,label):
 path=repo/name;need(pin(path)==pins[name],"whole pinned module before import")
 spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(pin(path)==pins[name],"whole pinned module after import");return m
def inverse(current,edits,basis):
 text=current.decode()
 for edit in reversed(edits):
  need(text.count(edit["after"])==edit["count"],"whole inverse selector")
  text=text.replace(edit["after"],edit["before"])
 need(text.encode()==basis,"every byte of complete original source")
 for edit in edits:
  need(text.count(edit["before"])==edit["count"],"whole forward selector")
  text=text.replace(edit["before"],edit["after"])
 need(text.encode()==current,"whole source forward/inverse")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ["repository","source-lock","output"]:p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-lock-sha256",required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
      and sys.version_info[:2]==(3,12),"assertion-enabled isolated CPython3.12")
 repo=a.repository.resolve(strict=True);lockpath=a.source_lock.resolve(strict=True)
 need(pin(lockpath)["sha256"]==a.source_lock_sha256,"entire explicit source lock")
 lock=json.loads(lockpath.read_bytes());pins=lock["files"]
 need(lock["schema"]=="heptatorch.five-axis2912.source-generation-ci-lock.v1"
      and lock["parent"]==SOURCE2904 and lock["new_native_or_Torch_execution_planned"]is False
      and len(pins)==lock["file_count"],"source-only independent task identity")
 need(pin(Path(__file__).resolve())==pins[CI+"/run.py"],"whole actual source coordinator")
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 shutil.copy2(lockpath,out/"source-lock.json")
 prior=load(repo,ROOT_MODULE,pins,"fiveaxis_fixed_original_source_custodian")
 before=prior.census(repo,pins);save(out/"inputs-before.json",before)
 copied=out/"repository";copied.mkdir()
 for name in sorted(pins):
  rel=PurePosixPath(name);need(not rel.is_absolute()and ".."not in rel.parts,"canonical exact source path")
  target=copied/name;target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(repo/name,target)
  need((target.stat().st_dev,target.stat().st_ino)!=( (repo/name).stat().st_dev,(repo/name).stat().st_ino),
       "independent source copy")
 need(prior.census(copied,pins)==before,"all full source copies")
 for name in pins:
  if name.endswith(".py"):ast.parse((copied/name).read_bytes(),filename=name)
 old_checker=load(copied,OLD_CHECKER,pins,"fiveaxis_unchanged_original_source_inverses")
 save(out/"unchanged-source-inverses.json",old_checker.verify(copied,pins))
 cold=load(copied,COLD_MODULE,pins,"fiveaxis_fixed_public_capsule_source_restorer")
 builder=load(copied,"tools/current_runtime/typed_leaf_four_axis2895_v1/build.py",pins,"fiveaxis_complete_python_process_capture")
 terminals=[];parent=None
 try:
  restoration=cold.restore(copied/"artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz",out/"restored")
  save(out/"public-capsule-restoration.json",restoration)
  parent=out/"restored/parent2849/aggregate.hepta";chain=[]
  stages=[*cold.CHAIN,("typed_leaf_four_axis2895_v1",2904,SOURCE2904["bytes"],SOURCE2904["sha256"])]
  for folder,count,size,digest in stages:
   name="tools/current_runtime/"+folder+"/compose.py";target=out/"source-chain"/str(count)
   terminal=builder.run([sys.executable,"-I","-S","-B",str(copied/name),
       "--parent",str(parent),"--output",str(target)],out/"processes"/("source-"+str(count)),1200)
   terminals.append(terminal);result=json.loads((target/"source-admission.json").read_bytes())
   need(result["functions"]==count and result["complete_parent_source_inverse"]is True
        and result["source"]==dict(bytes=size,sha256=digest)and pin(target/"aggregate.hepta")==result["source"],
        "whole exact original source stage "+str(count))
   module=load(copied,name,pins,"fiveaxis_whole_source_stage_"+str(count));rebuilt,admission=module.compose(parent)
   need(rebuilt==(target/"aggregate.hepta").read_bytes()and admission==result,
        "independent complete recomposition and all original admission fields")
   chain.append(dict(functions=count,source=result["source"],parent=pin(parent),admission=result,terminal=terminal))
   parent=target/"aggregate.hepta"
  need(pin(parent)==SOURCE2904,"exact frozen2904 immediate parent")
  save(out/"complete-source-chain.json",chain)

  producer=out/"candidate-producer";producer.mkdir()
  producer_names=["generate.py","compose.py","build.py","basis-hia-emitter.py","basis-source-checker.py"]
  for name in producer_names:
   shutil.copy2(copied/PRODUCTION/name,producer/name)
   need(pin(producer/name)==pins[PRODUCTION+"/"+name],"whole new candidate producer source")
  draft=(producer/"compose.py").read_bytes();(producer/"compose-draft.py").write_bytes(draft)
  terminals.append(builder.run([sys.executable,"-I","-S","-B",str(producer/"generate.py")],
      out/"processes/generate-five-axis-kernel",300))
  kernel=(producer/"kernels.hepta").read_bytes();ast.parse((producer/"generate.py").read_bytes())
  spec=importlib.util.spec_from_file_location("fiveaxis_full_draft_composer",producer/"compose-draft.py")
  draft_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(draft_module)
  original=draft_module.bodies(parent.read_text(),2904)
  kernels=draft_module.bodies(kernel.decode(),8)
  need(set(kernels)==set(draft_module.PUBLIC+draft_module.HELPERS),"exact five helpers and three public wrappers")
  preview=parent.read_text()
  for name in draft_module.PUBLIC:preview=draft_module.replace(preview,original[name],kernels[name])
  added={name:kernels[name]for name in draft_module.HELPERS}
  for name in draft_module.PUBLIC:
   alias="pentaleaf2904_previous_"+name.removeprefix("leaflayout2849_")
   need(alias not in original and alias not in added,"new complete original-body alias")
   added[alias]=draft_module.rename(original[name],name,alias)
  preview+="".join(added.values());expected=identity(preview.encode("ascii"))
  need(len(draft_module.bodies(preview,2912))==2912,"complete independent successor function population")
  (out/"independent-preview.hepta").write_text(preview)
  edits=[
   dict(before="SOURCE_BYTES=0",after="SOURCE_BYTES="+str(expected["bytes"]),count=1),
   dict(before="SOURCE_SHA256='PENDING_ACTUAL_COMPLETE_SOURCE'",after="SOURCE_SHA256='"+expected["sha256"]+"'",count=1),
   dict(before="KERNEL_SHA256='PENDING_ACTUAL_KERNEL_EMISSION'",after="KERNEL_SHA256='"+identity(kernel)["sha256"]+"'",count=1)]
  frozen=draft.decode()
  for edit in edits:
   need(frozen.count(edit["before"])==1,"one explicit candidate identity freeze")
   frozen=frozen.replace(edit["before"],edit["after"])
  inverse(frozen.encode(),edits,draft);ast.parse(frozen)
  (producer/"compose.py").write_text(frozen)
  freeze=dict(schema="heptatorch.five-axis2912.actual-source-identity-freeze.v1",draft=identity(draft),
      composer=identity(frozen.encode()),kernels=identity(kernel),source=expected,edits=edits,
      complete_original_draft_inverse=True,only_three_explicit_candidate_identity_constants_frozen=True,
      native_executed=False,Torch_executed=False)
  save(out/"source-identity-freeze.json",freeze)
  candidate=out/"candidate2912"
  terminals.append(builder.run([sys.executable,"-I","-S","-B",str(producer/"compose.py"),
      "--parent",str(parent),"--output",str(candidate)],out/"processes/complete2912-source-inverses",1200))
  result=json.loads((candidate/"source-admission.json").read_bytes())
  need(result["status"]=="PASS_COMPLETE_ACTUAL2904_AND2895_SOURCE_INVERSES_ONLY"
       and result["functions"]==2912 and result["unchanged_parent_functions"]==2901
       and result["complete_parent_source_inverse"]and result["complete_2895_ancestor_source_inverse"]
       and result["source"]==expected and result["plan"]["bytes"]==160 and result["plan"]["words"]==20
       and result["all_function_SSA_and_block_arities_checked"]and result["native_call_graph_acyclic"]
       and result["no_new_external_calls"]and result["entire_kernel_regenerated"],
       "whole source inverse, native-block arity, plan ABI and complete source identity")
  need((candidate/"aggregate.hepta").read_bytes()==preview.encode(),"all independent preview bytes equal full composer result")
  spec=importlib.util.spec_from_file_location("fiveaxis_actual_frozen_composer",producer/"compose.py")
  module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  regenerated,admission=module.compose(parent)
  need(regenerated==preview.encode()and admission==result,"entire independently regenerated source and every admission field")

  fixture=copied/FIXTURE/"fixture/five-active4.py";old_fixture=copied/"tests/typed_leaf_four_active4_v1/fixture/four-active4.py"
  fixture_admission=json.loads((copied/FIXTURE/"source-admission.json").read_bytes())
  inverse(fixture.read_bytes(),fixture_admission["substitutions"],old_fixture.read_bytes())
  reference_proof=json.loads((copied/FIXTURE/"reference-source-inverse.json").read_bytes())
  inverse((copied/FIXTURE/"reference.py").read_bytes(),reference_proof["edits"],
          (copied/"tests/typed_leaf_four_active4_v1/reference.py").read_bytes())
  build_proof=json.loads((copied/PRODUCTION/"build-source-inverse.json").read_bytes())
  inverse((copied/PRODUCTION/"build.py").read_bytes(),build_proof["edits"],
          (copied/"tools/current_runtime/typed_leaf_four_axis2895_v1/build.py").read_bytes())
  fm=load(copied,FIXTURE+"/fixture/five-active4.py",pins,"fiveaxis_actual_python_population_only")
  cases=fm.cases();need(len(cases)==4,"entire planned four-session population")
  for case in cases:
   need(case["shape"]==[2]*5 and case["base_strides"]==[2,3,4,8,16]
        and case["leaf_storage_elements"]==38 and case["expected_gradient_strides"]==[16,8,4,2,1],
        "actual pure Python exact five-axis case")
   need(len(fm.leaf_geometry(case)["physical_words"])==38
        and all(len(fm.seed_geometry(case,i)["physical_words"])==67 for i in range(3)),
        "all leaf and seed physical canary extents")
  save(out/"fixture-source-inverses-and-cases.json",dict(
      status="PASS_WHOLE_ORIGINAL_FOUR_FIXTURE_REFERENCE_BUILD_INVERSES_AND_PYTHON_CASES_ONLY",
      cases=cases,complete_old_sources_restored=True,original_observer_assertions_changed=False,
      Torch_executed=False,native_executed=False))
  terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/CONTROLS),
      "--source",str(candidate/"aggregate.hepta"),"--output",str(out/"integer-source-controls")],
      out/"processes/actual-emitted-integer-source-controls",1800))
  controls=json.loads((out/"integer-source-controls/report.json").read_bytes())
  need(controls["status"]=="PASS_EMITTED_FIVE_AXIS_INTEGER_SOURCE_PATHS_AND_EXPLICIT_SYNTHETIC_PLAN_CONTRACTS"
       and len(controls["semantic_negative_controls"])==3
       and all(row["rejected"]for row in controls["semantic_negative_controls"])
       and not controls["actual_native_HIA_executed"]and not controls["real_Owner_or_host_transaction_verified"],
       "complete source-only path controls with explicit synthetic contracts")
  after=prior.census(repo,pins);copied_after=prior.census(copied,pins)
  need(before==after==copied_after and pin(lockpath)["sha256"]==a.source_lock_sha256,"every original input unchanged")
  save(out/"inputs-after.json",after);save(out/"copied-inputs-after.json",copied_after)
  report=dict(status="PASS_ACTUAL_PYTHON_EMISSION_AND_COMPLETE_FIVE_AXIS2912_SOURCE_GATES_ONLY",
      source_chain=[2849,2873,2876,2885,2894,2895,2904,2912],fixed_inputs=len(pins),
      source=expected,kernels=identity(kernel),frozen_composer=identity(frozen.encode()),
      source_admission=pin(candidate/"source-admission.json"),whole2904_parent_and2895_ancestor_inverses=True,
      complete2912_function_SSA_and_callgraph=True,all_blocks_at_most16_parameters=True,
      complete160_byte20_word_packed_plan=True,source_controls=pin(out/"integer-source-controls/report.json"),
      complete_original_observer_source_inverses=True,actual_five_case_generator_rows=cases,
      original4_cases_planned=4,native_cases_executed=0,Torch_reference_cases_executed=0,
      real_Owner_or_host_transaction_verified=False,old_unknown19713_or83086_restarted=False,
      original876_job50126712442_restarted=False,prior_native_qualification_transferred=False,
      runtime_qualified=False,full_pytorch_rewrite_complete=False,processes=terminals)
  save(out/"qualification.json",report)
  print(json.dumps({k:report[k]for k in ["status","source","kernels","fixed_inputs","native_cases_executed"]}),flush=True)
 except BaseException:
  save(out/"failure.json",dict(status="FAIL_FIVE_AXIS_SOURCE_GENERATION_OR_CONTROL",
      traceback=traceback.format_exc(),returned_processes=terminals,native_executed=False,Torch_executed=False))
  raise
 finally:
  after=prior.census(repo,pins);copied_after=prior.census(copied,pins)
  save(out/"final-input-readback.json",dict(original=after,copied=copied_after))
  need(before==after==copied_after and pin(lockpath)["sha256"]==a.source_lock_sha256,"all complete fixed source inputs unchanged")
if __name__=="__main__":main()

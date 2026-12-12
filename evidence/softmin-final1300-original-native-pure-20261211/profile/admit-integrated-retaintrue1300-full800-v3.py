#!/usr/bin/env python3
"""Fresh complete1300-to-original800 source admission and one actual cold image.
No native execution, numerical qualification transfer, process launch or reference rerun.
Every call re-executes the unchanged original full800 source inverses.
"""
import hashlib,json,stat,struct,sys,time,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";C=B/"continuation-inputs";T=R/"tools/current_runtime"
S=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
PARENT1257="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
ANCESTRY=C/"admit-retaintrue-math1300-source-v1.py"
ANCESTRY_SHA="d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb"
GENERATOR=C/"derive-retaintrue-math1300-source-v1.py"
GENERATOR_SHA="5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951"
COMPOSED=B/"integrated-math-targeted1295-draft-v1/source-v1/whole-parent-inverses.json"
COMPOSED_SHA="48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce"
BUILDER_SHA="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
READER=T/"unified_cpu/qualify.py"
READER_SHA="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
INSPECTOR=R/"tools/stack_budget/inspect_stack.py"
INSPECTOR_SHA="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
OLD_PROFILE=T/"logsoftmax_private_nan1257_runtime_qualification_v2/source_profile.py"
OLD_PROFILE_SHA="f8db9027b1140f0d31a0275b6c5580ace0e61cbce0db516f9b87a0a96622f63c"
OLD_BUILD=B/"logsoftmax-private-nan1257-native-v2/full-native-build"
OLD_BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
FINAL_CONFIG=json.loads("{\"build_directory\":\"/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1300-draft-v1/native-build-v1/cold\",\"build_sha256\":\"584b5f7502248ebc16f076a85db6ba8c71dfd3d5874b8ef9b78a6b372f288ca1\",\"native_sha256\":\"1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a\",\"cold_report_sha256\":\"123ab8c281066ecf83679619f451b892be8f5c7767816d39019b6a82a8163972\",\"cold_terminal_sha256\":\"ec21e3f8a8090dd130ef0408803e9bb622decb4241f5273b295a9d73858d9f69\",\"cold_output_sha256\":\"d50c67abd8365c0801727c7ca76ebc6067efe0049b147e09c522e2e848cb32c0\",\"cold_controller\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-retaintrue-math1300-native-build-v1.py\",\"cold_controller_sha256\":\"d97286333e332564848406e2127071a9ad28ebe562bd0531fd074c8422c5ea06\",\"cold_job\":\"1a26730deb3-10ced-ae27\",\"original_admit_function_sha256\":\"bed1313ffa4d7984d5cc260817526542ad267f27bc3d0660d63f639b5c6bc8d5\"}")
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError("independent1300 complete-source admission: "+message)
def unique(pairs):
 out={}
 for key,value in pairs:
  need(key not in out,"duplicate JSON key");out[key]=value
 return out
def decode(raw):return json.loads(raw,object_pairs_hook=unique)
class Inputs:
 def __init__(self,outer):self.outer=outer;self.files={}
 def bind(self,path,expected=None):
  path=Path(path);a=path.lstat()
  need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical regular single-link input "+str(path))
  raw=path.read_bytes();z=path.lstat()
  sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
  need(sig(a)==sig(z)and len(raw)==a.st_size and(expected is None or sha(raw)==expected),"complete stable pinned input "+str(path))
  need(self.outer(path,expected)==raw,"caller captured entire file "+str(path))
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
  need(str(path)not in self.files or self.files[str(path)]==row,"entire repeated input identity "+str(path))
  self.files[str(path)]=row
  return raw
 def recheck(self):
  before=dict(self.files)
  for path,row in before.items():need(len(self.bind(Path(path),row["sha256"]))==row["bytes"],"complete final reread")
  need(self.files==before,"closed complete input census")
def load(path,pin,name,inputs):
 raw=inputs.bind(path,pin);module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module

def admit_cold(directory,inputs):
 original=inputs.bind(READER,READER_SHA)
 start=original.index(b"def admit_build(repo, directory):\n")
 end=original.index(b"\ndef ",start+4)
 body=original[start:end]
 need(sha(body)==FINAL_CONFIG["original_admit_function_sha256"],"whole original native build verifier body")
 before='builder = load("unified_build_checks", repo / "tools/current_runtime/build.py")'
 after='builder = load("unified_build_checks", S / "build.py")'
 text=body.decode();need(text.count(before)==1,"one explicit support-aware builder path")
 derived=text.replace(before,after,1)
 need(derived.count(after)==1 and derived.replace(after,before,1).encode()==body,"whole original build verifier inverse")
 def captured_load(name,path):
  path=Path(path)
  pins={S/"build.py":BUILDER_SHA,INSPECTOR:INSPECTOR_SHA}
  need(path in pins,"only exact original builder and inspector imports")
  return load(path,pins[path],name,inputs)
 namespace=dict(__name__="independent1300_original_build_predicates",load=captured_load,
                S=S,json=json,struct=struct,sha=sha)
 exec(compile(derived,str(READER)+"#independent-builder-path","exec",dont_inherit=True,optimize=0),namespace)
 built,physical=namespace["admit_build"](R,directory)
 for path,raw in physical.items():need(inputs.bind(path,sha(raw))==raw,"every complete original native build input")
 need(built["source_sha256"]==SOURCE and built["native_sha256"]==FINAL_CONFIG["native_sha256"]and built["functions"]==1300
      and len(built["units"])==26 and len(built["processes"])==27 and built["runtime_qualified"]is False
      and built["result_executable_executed"]is False,"actual own26-object build only")
 need(inputs.bind(directory/"runtime.hepta",SOURCE)==inputs.bind(S/"aggregate.hepta",SOURCE),"entire actual linked source equals actual admitted source")
 root=directory.parent
 report=decode(inputs.bind(root/"report.json",FINAL_CONFIG["cold_report_sha256"]))
 terminal=decode(inputs.bind(root/"authoritative-terminal.json",FINAL_CONFIG["cold_terminal_sha256"]))
 output=decode(inputs.bind(root/"authoritative-output.json",FINAL_CONFIG["cold_output_sha256"]))
 inputs.bind(Path(FINAL_CONFIG["cold_controller"]),FINAL_CONFIG["cold_controller_sha256"])
 need(terminal["job_id"]==output["job_id"]==FINAL_CONFIG["cold_job"]and terminal["state"]=="succeeded"
      and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True
      and terminal["terminal_publication_confirmed"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,
      "own actual successful cold job authority")
 for stream in ("stdout","stderr"):
  row=output[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw)
       and raw==row["text"].encode()and terminal["log_bytes"][stream]["seen"]==terminal["log_bytes"][stream]["stored"]==len(raw)
       and terminal["log_errors"][stream]is None and terminal["log_truncated"][stream]is False
       and terminal["log_synced"][stream]is True,"own complete durable cold output")
 need(output["stdout"]["size"]==782 and output["stderr"]["size"]==0,"exact complete actual cold output lengths")
 rows=[decode(line)for line in output["stdout"]["text"].splitlines()]
 need(len(rows)==3 and rows[0]==dict(stage="original-cold-builder-and-fixed-stack-inspector",source_sha256=SOURCE,objects_reused=False)
      and rows[1]=={k:built[k]for k in ("status","source_sha256","functions","units_planned","native_sha256","runtime_qualified")}
      and rows[2]=={k:report[k]for k in ("status","source_sha256","native_sha256","native_bytes","runtime_executed","seconds")},
      "all actual emitted cold records match entire physical reports")
 need(report["status"]=="PASS_RETAINTRUE_MATH1300_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY"
      and report["source_sha256"]==SOURCE and report["functions"]==1300 and report["native_sha256"]==built["native_sha256"]
      and report["actual_build_report_sha256"]==FINAL_CONFIG["build_sha256"]and report["native_bytes"]==built["native_bytes"]
      and report["all26_complete_cold_objects_match_prior"]is True and report["all_inputs_unchanged"]is True
      and report["runtime_executed"]is False and report["native_numerical_qualification"]is False
      and report["whole800_source_seal"]is False and report["full_pytorch_rewrite_complete"]is False,
      "cold-only scope retained; no transferred numerical or source qualification")
 for key in ("compiler_sha256","linker_sha256","stack_inspector_sha256","stack"):
  need(report[key]==built[key],"entire cold tool and stack identity "+key)
 need(report["original_limits"]==built["limits"]and report["independent_build_sha256"]==BUILDER_SHA
      and len(report["complete_object_comparisons"])==26,"unchanged complete cold limits and comparisons")
 for row,unit in zip(report["complete_object_comparisons"],built["units"],strict=True):
  need(row==dict(name=unit["name"],source_sha256=unit["source_sha256"],object_sha256=unit["object_sha256"],bytes=unit["object_bytes"]),"complete own cold object comparison")
 for path,row in report["inputs"].items():
  need(len(inputs.bind(Path(path),row["sha256"]))==row["bytes"],"complete actual cold source and model dependency")
 return built,dict(original_module_sha256=sha(original),original_function_sha256=sha(body),
                   actual_function_sha256=sha(derived.encode()),complete_function_inverse=True,
                   edits=[dict(before=before,after=after,count=1)],all_original_build_predicates_preserved=True,
                   source_appropriate_builder_sha256=BUILDER_SHA,actual_cold_job=FINAL_CONFIG["cold_job"],
                   cold_report_sha256=FINAL_CONFIG["cold_report_sha256"])


def deterministic_source_diagnostics(actual):
 required={"schema","complete_original_functions","input_nodes_executed","input_map_full_byte_reread_reuses",
           "source_verifications_actually_executed","complete_derivations","captured_physical_inputs",
           "full_transaction_file_identity","source_proof_cache_used","cross_profile_cache_used",
           "original_module_or_function_modified","closed","native_executed","qualification_granted"}
 need(set(actual)==required,"entire original diagnostic schema")
 stable=decode(enc(actual))
 for original,row in zip(actual["complete_original_functions"],stable["complete_original_functions"],strict=True):
  need(set(original)=={"path","function","seconds","whole_function_executed","input_result_shared"}
       and type(original["seconds"])in (int,float)and 0<=original["seconds"]<float("inf")
       and original["whole_function_executed"]is True,"complete executed original function record and measured time")
  del row["seconds"]
 need(set(actual["full_transaction_file_identity"])==set(actual["captured_physical_inputs"]),
      "every complete transaction identity retained")
 for path,identity in actual["full_transaction_file_identity"].items():
  need(type(identity)is tuple and len(identity)==7 and all(type(v)is str for v in identity)
       and stable["full_transaction_file_identity"][path]==list(identity),"all seven exact metadata fields preserved as JSON arrays")
 return stable

def admit_complete_source(inputs):
 helper=load(ANCESTRY,ANCESTRY_SHA,"independent1300_actual_source_admission",inputs)
 actual,own=helper.admit(inputs.bind)
 need(sha(actual)==SOURCE and own["functions"]==1300 and own["whole_parent_and_893e_inverses"]is True
      and own["old_qualification_transferred"]is False,"fresh actual complete1300 source and no transferred acceptance")
 generator=load(GENERATOR,GENERATOR_SHA,"independent1300_complete_ancestry_again",inputs)
 chain=generator.verify_complete_ancestry(actual,inputs.bind)
 for path,raw in list(generator.g.WATCH.items()):
  need(inputs.bind(path,sha(raw))==raw,"entire generator import dependency")
 inputs.bind(generator.FRAMEWORK,generator.FRAMEWORK_SHA)
 composite=chain["restorations"]["composedaae68"]
 recipe_file=decode(inputs.bind(COMPOSED,COMPOSED_SHA))
 need(sha(composite)==recipe_file["source_sha256"]and len(composite)==recipe_file["source_bytes"]
      and recipe_file["functions"]==1295 and recipe_file["whole_parent_byte_inverses"]is True
      and recipe_file["all_three_physical_parent_restorations_equal"]is True
      and recipe_file["native_qualification_transferred"]is False,"whole actual composed1295 source ancestor")
 parser=load(S/"build.py",BUILDER_SHA,"independent1300_whole_composition_parser",inputs)
 parsed=parser.parse_source(composite)
 need(parsed["functions"]==1295,"complete composed1295 function census")
 parents=recipe_file["parents"]
 need(len(parents)==3 and {row["name"]for row in parents}=={"canonical1233","logsoftmax1257","retained1271"},
      "three complete physical parent inverse recipes")
 restored_math=None;parent_records=[]
 for row in parents:
  overrides={}
  for entry in row["overrides"]:
   name=entry["name"];body=entry["original_body"].encode()
   need(name not in overrides and sha(body)==entry["original_sha256"]
        and sha(parsed["definitions"][name])==entry["candidate_sha256"],"whole original and candidate override bodies")
   overrides[name]=body
  order=row["function_order"]
  need(len(order)==len(set(order))and set(overrides)<=set(order),"exact complete original function order")
  restored=row["header"].encode()+b"".join(overrides[name]if name in overrides else parsed["definitions"][name]for name in order)
  need(len(restored)==row["bytes"]and sha(restored)==row["sha256"]
       and restored==inputs.bind(Path(row["source_path"]),row["sha256"]),"every complete physical parent restored")
  parent_records.append(dict(name=row["name"],bytes=len(restored),sha256=sha(restored),whole_byte_inverse=True))
  if row["name"]=="logsoftmax1257":restored_math=restored
 need(restored_math is not None and sha(restored_math)==PARENT1257
      and restored_math==inputs.bind(OLD_BUILD/"runtime.hepta",PARENT1257),"complete actual1300-to-actual1257 source chain")
 old=load(OLD_PROFILE,OLD_PROFILE_SHA,"independent1300_unchanged_original800_source_verifier",inputs)
 old_built,canonical,old_proof=old.admit(R,OLD_BUILD,OLD_BUILD_SHA,inputs)
 need(old_built["source_sha256"]==PARENT1257 and sha(canonical)==CANONICAL
      and inputs.candidate_source_inverse==old_proof and inputs.candidate_canonical800==canonical,
      "fresh complete original800 inverse on entire actual restored1257 source")
 diagnostics=inputs.source_input_diagnostics
 need(diagnostics["closed"]is True and diagnostics["source_proof_cache_used"]is False
      and diagnostics["cross_profile_cache_used"]is False and diagnostics["original_module_or_function_modified"]is False
      and diagnostics["source_verifications_actually_executed"]==56
      and all(row["complete_inverse"]is True for row in diagnostics["complete_derivations"]),
      "all original56 complete source inverses executed inside this call")
 return dict(schema="heptatorch.independent1300.complete-actual-source-to-original800.v1",
             source_sha256=SOURCE,canonical800_sha256=sha(canonical),functions=1300,
             whole_actual_to_original800_source_chain_verified=True,
             complete_current_source_proof=own,complete_math_layer_inverses=chain["math_layer_inverses"],
             complete_ancestry_stages=chain["stages"],composed_physical_parents=parent_records,
             original1257_source_sha256=PARENT1257,
             original_full800_proof=old_proof,original_full800_proof_sha256=sha(enc(old_proof)),
             original_source_input_sharing=inputs.source_input_sharing,
             original_complete_derivation_diagnostics=deterministic_source_diagnostics(diagnostics),
             original_full800_recomputed_in_this_invocation=True,
             source_proof_results_cached=False,cross_profile_cache=False,
             native_qualification_transferred=False,full_pytorch_rewrite_complete=False),diagnostics

def admit(build_directory,*,expected_build_sha256,expected_native_sha256,bind,observations=None):
 need(sys.flags.optimize==0,"assertions enabled")
 directory=Path(build_directory)
 need(directory.is_absolute()and directory==Path(FINAL_CONFIG["build_directory"])
      and directory.resolve(strict=True)==directory,"exact actual new cold directory")
 need(expected_build_sha256==FINAL_CONFIG["build_sha256"]and expected_native_sha256==FINAL_CONFIG["native_sha256"],
      "externally fixed actual new build and image pins")
 need(callable(bind),"caller whole-file capture required")
 started=time.monotonic();inputs=Inputs(bind)
 inputs.bind(Path(__file__).resolve())
 inputs.bind(directory/"build.json",expected_build_sha256)
 inputs.bind(directory/"heptatorch",expected_native_sha256)
 inputs.bind(directory/"runtime.hepta",SOURCE)
 built,build_proof=admit_cold(directory,inputs)
 source_proof,diagnostics=admit_complete_source(inputs)
 inputs.recheck()
 profile=dict(build_directory=str(directory),build_sha256=expected_build_sha256,
              source_sha256=SOURCE,native_sha256=expected_native_sha256,functions=1300)
 physical=dict(schema="heptatorch.independent1300.fresh-source-and-own-cold-profile.v1",
               source_inverse=source_proof,independent_cold_builds=1,
               cold_build_proof=build_proof,complete_build_report=built,
               complete_physical_inputs=inputs.files,complete_physical_inputs_sha256=sha(enc(inputs.files)),
               cold_source_scope_only=True,native_execution_performed=False,
               original_native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 if observations is not None:
  need(callable(observations),"optional outer timing observation callback")
  observations(decode(enc(dict(seconds=time.monotonic()-started,original_source_diagnostics=diagnostics))))
 return profile,physical

"""Derive the entry profile against an explicit complete new cold-consumer lock."""
import argparse,ast,hashlib,json,sys,types
from pathlib import Path
PACKAGE=Path("tools/current_runtime/f64_factory3485_entry_profile_v1")
OLD_PROFILE="1bd1f847ea24d4700155831aa54fbd1ea7191c2710697e31202741614464f560"
OLD_CONTROLS="f15294e063baa08c3e56d0c2945b9fcbef9a93b6edec58d523c0dd3b93339ebf"
RUNTIME="b86a380ad2686c1b62e54abe9f22e958f7da5611129d4394dd7518d1cd4b1e24"
PARTITION="8c727f558fccc6e951301891b3448e18b13c1de69dbafffa0e016bb6e909716b"
INTERPRETER="1df4d4beda6aa0c3d7757d4a35dbc3dce9d89ddb957f04503160b1145c94b09e"
SOURCE="bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8"
PROFILE="SOURCE_DERIVED_FRESH_COLD_3485_ENTRY_PARAMETERS"
sha=lambda b:hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def derive(original,changes):
 text=original.decode();edits=[]
 for label,before,after in changes:
  assert text.count(before)==1 and before!=after,label
  offset=text.index(before)
  edits.append(dict(label=label,offset=offset,before=before,after=after))
  text=text[:offset]+after+text[offset+len(before):]
 reverse=text
 for edit in reversed(edits):
  offset,after=edit["offset"],edit["after"]
  assert reverse[offset:offset+len(after)]==after
  reverse=reverse[:offset]+edit["before"]+reverse[offset+len(after):]
 assert reverse.encode()==original
 compile(text,"whole-entry-profile-derivation","exec",dont_inherit=True,optimize=0)
 return text.encode(),dict(original_bytes=len(original),original_sha256=sha(original),
  derived_bytes=len(text.encode()),derived_sha256=sha(text.encode()),
  complete_previous_file_restored=True,changes=edits)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--repository",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True)
 p.add_argument("--cold-consumer",type=Path,required=True)
 p.add_argument("--expected-cold-lock-sha256",required=True)
 args=p.parse_args()
 NEW=args.repository.resolve(strict=True)/PACKAGE
 output=args.output.absolute()
 assert output.parent.resolve(strict=True)==output.parent and not output.exists() and not output.is_symlink()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 path=NEW/"basis-prior-profile.py";original=path.read_bytes();assert sha(original)==OLD_PROFILE
 B=types.ModuleType("entry_profile_original_inputs");B.__file__=str(path);sys.modules[B.__name__]=B
 exec(compile(original,str(path),"exec",dont_inherit=True,optimize=0),B.__dict__)
 inputs=B.Inputs();assert inputs.bind(path,OLD_PROFILE)==original
 inputs.bind(Path(__file__).resolve())
 cold=args.cold_consumer.resolve(strict=True)
 lock_raw=inputs.bind(cold/"inputs.json",args.expected_cold_lock_sha256);lock=B.parse(lock_raw)
 assert lock["profile"]==PROFILE and len(lock["files"])>=14
 for name,row in lock["files"].items():
  relative=Path(name);assert not relative.is_absolute() and ".." not in relative.parts
  inputs.record(cold/relative,row)
 values={n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(inputs.bind(cold/"custody.py")).body
  if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
  and n.targets[0].id in ("SOURCE","PROFILE")}
 assert values==dict(SOURCE=dict(bytes=11582524,sha256=SOURCE),PROFILE=PROFILE)
 inputs.bind(NEW/"source_partition.py",PARTITION);inputs.bind(NEW/"source_interpreter.py",INTERPRETER)
 inputs.bind(NEW/"runtime_binding.py",RUNTIME)
 changes=[
 ("whole entry source","8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f",SOURCE),
 ("entry unit prefix",'FUNCTIONS, UNITS, PREFIX = 3485, 30, "hiafactory3485final"','FUNCTIONS, UNITS, PREFIX = 3485, 30, "hiafactory3485entry"'),
 ("explicit entry cold profile","SOURCE_DERIVED_FRESH_COLD_3485_FINAL_FE_AND_ARGUMENT",PROFILE),
 ("actual complete entry cold lock","89f7ce834da659844c4ea4998d39c5d4a0745a205394bac4cedc75d87cd624dd",args.expected_cold_lock_sha256),
 ("whole entry partition","a4653a8aeb8d76da7e4338f85a1b4c9009884b40fe59cabe2250e1c9787f0bb9",PARTITION),
 ("fixed original source interpreter selector",'RUNTIME_BINDING_SHA = "'+RUNTIME+'"','RUNTIME_BINDING_SHA = "'+RUNTIME+'"\nSOURCE_INTERPRETER_SHA = "'+INTERPRETER+'"'),
 ("entire source population includes selector",'return [Path(__file__).resolve(), HERE / "runtime_binding.py", HERE / "source_partition.py",','return [Path(__file__).resolve(), HERE / "runtime_binding.py", HERE / "source_interpreter.py",\n            HERE / "source_partition.py",'),
 ("bind complete selector source",'inputs.bind(HERE / "runtime_binding.py", RUNTIME_BINDING_SHA)','inputs.bind(HERE / "runtime_binding.py", RUNTIME_BINDING_SHA)\n    inputs.bind(HERE / "source_interpreter.py", SOURCE_INTERPRETER_SHA)'),
 ("select original recorded source executable",'    inputs.record(reader, lock["files"]["binding.py"])',
  '    inputs.record(reader, lock["files"]["binding.py"])\n'
  '    selector = load(HERE / "source_interpreter.py", "entry3485_original_source_interpreter",\n'
  '                    inputs, SOURCE_INTERPRETER_SHA)\n'
  '    source_python, source_interpreter = selector.select(inputs, first, second,\n'
  '        source=dict(bytes=11582524, sha256=SOURCE), cold_profile=COLD_PROFILE, parse=parse)'),
 ("use original source argv0",'argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(reader),',
  'argv = [source_python, "-I", "-S", "-B", str(reader),'),
 ("retain whole selector result",'complete_terminal=terminal, complete_report_retained=True), output',
  'complete_terminal=terminal, complete_report_retained=True,\n                        original_source_interpreter=source_interpreter), output'),
 ("complete entry source byte count",'len(source) == 11582508','len(source) == 11582524'),
 ("explicit current metadata entry",'tools/current_runtime/f64_factory3485_final_profile_v1/runtime_binding.py',
  'tools/current_runtime/f64_factory3485_entry_profile_v1/runtime_binding.py')]
 candidate,profile_proof=derive(original,changes)
 before_tree,after_tree=ast.parse(original),ast.parse(candidate)
 before_names=[n.name for n in before_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
 after_names=[n.name for n in after_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
 assert before_names==after_names
 profile_proof["complete_definition_population_unchanged"]=before_names
 controls_original=inputs.bind(NEW/"basis-prior-helper_controls.py",OLD_CONTROLS)
 count=len(lock["files"])+1
 control_changes=[
 ("complete actual cold population",'need(backend_files == 15, "all15 final cold-consumer inputs")',
  'need(backend_files == '+str(count)+', "all'+str(count)+' entry cold-consumer inputs")'),
 ("additional old-source refusal argument",'    ap.add_argument("--reject-cold-consumer", type=Path)',
  '    ap.add_argument("--reject-cold-consumer", type=Path)\n    ap.add_argument("--reject-previous-source-consumer", type=Path)'),
 ("reject the complete previous source lock",'    inputs.recheck(); source_inputs.recheck()',
  '    rejected_previous_source_lock = None\n'
  '    if args.reject_previous_source_consumer is not None:\n'
  '        previous = args.reject_previous_source_consumer.resolve(strict=True)\n'
  '        previous_raw = inputs.bind(previous / "inputs.json")\n'
  '        reject("previous complete 8c source cold-consumer lock", lambda: P.backend(P.Inputs(), previous))\n'
  '        rejected_previous_source_lock = dict(path=str(previous / "inputs.json"), bytes=len(previous_raw),\n'
  '                                             sha256=sha(previous_raw), rejected=True)\n'
  '    inputs.recheck(); source_inputs.recheck()'),
 ("retain extra source refusal",'        rejected_complete_consumer_lock=rejected_consumer_lock,',
  '        rejected_complete_consumer_lock=rejected_consumer_lock,\n        rejected_previous_source_consumer_lock=rejected_previous_source_lock,')]
 helper,helper_proof=derive(controls_original,control_changes)
 inputs.recheck()
 proof=dict(schema="heptatorch.entry3485.complete-profile-consumer-derivation.v1",
  source=dict(bytes=11582524,sha256=SOURCE),prefix="hiafactory3485entry",
  cold_profile=PROFILE,cold_consumer=str(cold),cold_lock_sha256=sha(lock_raw),
  complete_cold_files=count,profile=profile_proof,helper_controls=helper_proof,
  runtime_binding_whole_bytes_unchanged=True,runtime_binding_sha256=RUNTIME,
  original_source_runner_unchanged=True,all_original_helper_refusals_preserved=10,
  additional_previous_source_lock_refusal=1,original_96_artifact_population_preserved=True,
  source_interpreter_sha256=INTERPRETER,source_partition_sha256=PARTITION,
  full_source_reader_and_all_original_numerical_predicates_unchanged=True,
  actual_two_cold_admitted=False,native_executed=False,Torch_executed=False,
  original35_numerically_qualified=False,full_pytorch_rewrite_complete=False)
 produced={"profile.py":candidate,"helper_controls.py":helper,"profile-derivation.json":encoded(proof)}
 assert all(not (NEW/name).exists() and not (NEW/name).is_symlink() for name in produced)
 output.mkdir(mode=0o755)
 (output/"executed.py").write_bytes(inputs.bind(Path(__file__).resolve()))
 result={}
 for name,raw in produced.items():
  path=NEW/name
  with path.open("xb") as stream:stream.write(raw)
  path.chmod(0o644);assert path.read_bytes()==raw
  result[name]=dict(bytes=len(raw),sha256=sha(raw))
 inputs.recheck()
 report=dict(schema=proof["schema"],status="PASS_COMPLETE_PROFILE_SOURCE_DERIVATION_ONLY",
  proof=proof,produced=result,complete_original_input_records=inputs.records,
  original_inputs_unchanged=True,helper_controls_executed=False,
  actual_two_cold_admitted=False,native_executed=False,Torch_executed=False)
 raw=encoded(report)
 with (output/"report.json").open("xb") as stream:stream.write(raw)
 assert (output/"report.json").read_bytes()==raw
 print(json.dumps(dict(status=report["status"],produced=result,
  report_bytes=len(raw),report_sha256=sha(raw),helper_controls_executed=False),sort_keys=True))
if __name__=="__main__":main()

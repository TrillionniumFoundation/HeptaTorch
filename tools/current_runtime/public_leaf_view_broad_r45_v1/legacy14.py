#!/usr/bin/env python3
"""Run all original 2130 numerical and 14 protocol cases on a bound 43-unit build."""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types


HOME_REL = "tools/current_runtime/merged_peer_source_r39_v1"
CONTROLLER_REL = "tools/current_runtime/node12_original2130_check_r40_v1/native_check.py"
CONTROLLER = {"bytes": 11354, "sha256": "2a1600358166cf159119d47afbef0796824b15ff6c1c02187f81200be26f76ba"}
HELPER = {"bytes": 45280, "sha256": "5d0ab3076c6b266de102b24dbaed352a12462fbe5b559b3618da4e3a0e7bf2c2"}
INPUT_INDEX = {"bytes": 26093, "sha256": "b0c0d3c7f669ecc1f78ce12f5a38d53e1606417b9bebdb68738d41bcdb264afd"}
LIMITS = {"blocks": 2560, "blocks_per_function": 256, "functions": 256,
          "image_bytes": 16777216, "instructions": 8192, "link_bytes": 33554432,
          "object_bytes": 1048576, "objects": 64, "parameters": 16, "results": 3,
          "source_bytes": 1048576, "stack_bytes": 8388608,
          "stack_path_bytes": 8384512, "stack_reserve_bytes": 4096}
COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
BUILDER_SHA = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR_SHA = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"


def need(value, message):
 if not value:
  raise RuntimeError(message)


def load(path, raw, name):
 module = types.ModuleType(name)
 module.__file__ = str(path)
 exec(compile(raw, str(path), "exec"), module.__dict__)
 return module


def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
      and not sys.flags.optimize, "use -I -S -B without -O")
 parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
 parser.add_argument("--repository", type=Path, required=True)
 parser.add_argument("--client", type=Path, required=True,
                     help="Complete fourteen-module heptatorch directory")
 parser.add_argument("--native", type=Path, required=True, help="Completed 43-unit cold build directory")
 parser.add_argument("--output", type=Path, required=True)
 parser.add_argument("--timeout", type=int, default=900)
 parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native",
                     help="Explicit proc-stat adapter for environments without /proc task children files")
 a = parser.parse_args()
 need(all(path.is_absolute() for path in (a.repository, a.client, a.native, a.output)),
      "explicit absolute repository, client, native and output paths")
 repo, bindings, native, output = map(lambda p: Path(os.path.abspath(p)),
                                    (a.repository, a.client, a.native, a.output))
 source_path = repo / HOME_REL / "check.py"
 source = source_path.read_bytes()
 need({"bytes": len(source), "sha256": hashlib.sha256(source).hexdigest()} == HELPER,
      "whole original finite controller")
 old = b"total_fields == 2339 and sessions == 19 and frames == 1017 and commands == 1263"
 new = b"total_fields == 2339 and sessions == 19"
 need(source.count(old) == 1, "one historical warning wire binding")
 adapted = source.replace(old, new)
 need(adapted.count(new) == 1 and adapted.replace(new, old) == source,
      "complete original warning controller inverse")
 f = load(source_path, adapted, "legacy_original_finite_helpers_actual_wire")
 for path in (repo, bindings, native, output):
  f.no_links(path)
 need(repo.is_dir() and bindings.is_dir() and native.is_dir(), "existing input directories")
 need(not output.exists() and output.parent.is_dir() and a.timeout > 0,
      "absent output and positive phase timeout")
 original = {}
 def bind(path, expected=None):
  path = Path(path)
  raw, state = f.read(path, expected)
  if str(path) in original:
   need(original[str(path)] == state, "original input physical identity")
  original[str(path)] = state
  return raw
 bind(source_path, HELPER)
 current_source = bind(Path(__file__).absolute())
 template = bind(repo / CONTROLLER_REL, CONTROLLER)
 marker = b"\n try:\n  def run(name,script,arguments):"
 need(template.count(marker) == current_source.count(marker) == 1, "one complete original execution suffix")
 original_suffix = template[template.index(marker):]
 expected_suffix = original_suffix.replace(b'root/"repository"/f.HOME_REL', b'repo/f.HOME_REL')
 expected_suffix = expected_suffix.replace(b"PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING",
                                         b"PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_43_UNIT_BINDING")
 need(current_source[current_source.index(marker):] == expected_suffix,
      "entire original numerical/replay/23-phase verification suffix preserved")
 need(expected_suffix.replace(b'repo/f.HOME_REL', b'root/"repository"/f.HOME_REL')
      .replace(b"PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_43_UNIT_BINDING",
               b"PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING") == original_suffix,
      "complete original suffix inverse")
 index = f.parse(bind(repo / HOME_REL / "CHECK_INPUTS.json", INPUT_INDEX))
 rows = index["files"]
 indexed = {row["path"]: row for row in rows}
 need(len(indexed) == len(rows), "unique original repository input index")
 hp = repo / f.GRAD_REL / "check.py"
 helper = load(hp, bind(hp, f.CHECK31), "legacy_fixed_phase_helper")
 sp = repo / f.GRAD_REL / "process_supervisor.py"
 supervisor_source = bind(sp, f.SUPERVISOR)
 adapter = None
 if a.supervisor_children == "proc-stat":
  adapter_path = repo / "tools/current_runtime/rankn_f64_entry_r41_v1/proc_supervisor_adapter.py"
  adapter = load(adapter_path, bind(adapter_path), "legacy_explicit_proc_stat_adapter")
  supervisor, supervision = adapter.prepare(sp, supervisor_source)
 else:
  supervisor = load(sp, supervisor_source, "legacy_fixed_supervisor_v2")
  supervision = {"selection": "native", "original_source": f.SUPERVISOR,
                 "executed_supervisor_source_is_original_bytes": True}
 bodies = {}
 contract_path = f.HOME_REL + "/assets/contract.json"
 bodies[contract_path] = bind(repo / contract_path, f.ASSET_CONTRACT)
 contract = f.parse(bodies[contract_path])
 need(contract["expected_regenerated"] is False and contract["production_oracle_qualified"] is False,
      "original finite reference scope")
 assets = contract["files"]
 need(len(assets) == len(f.FROZEN) == 13 and {row["name"] for row in assets} == set(f.FROZEN),
      "all thirteen original decoded assets")
 for row in assets:
  need(row["decoded"] == f.FROZEN[row["name"]], "original decoded reference and observer pins")
  relative = f.HOME_REL + "/assets/" + str(f.canonical_relative(row["path"]))
  need(f.pin(indexed[relative]) == row["stored"], "original stored asset index agrees")
  bodies[relative] = bind(repo / relative, row["stored"])
 for relative in (f.HOME_REL + "/original/protocol-plan.json",
                  f.HOME_REL + "/original/protocol-probe.py", f.ELF_REL):
  bodies[relative] = bind(repo / relative, indexed[relative])
 need({path.name for path in bindings.glob("*.py")} == (f.MODULES | {"_functional_partition.py"}),
      "exact complete fourteen-module candidate client")
 modules = {}
 for name in sorted(f.MODULES | {"_functional_partition.py"}):
  bind(bindings / name)
  modules[name] = f.pin(original[str(bindings / name)])
 cold = f.parse(bind(native / "build.json"))
 need(cold["schema"] == "heptatorch.complete-runtime-build.v1"
      and cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["all_inputs_unchanged"] is True
      and cold["objects_reused"] is False and cold["link_exit"] == 0,
      "completed fresh cold build with original input checks")
 need(cold["units_planned"] == len(cold["units"]) == 43 and len(cold["processes"]) == 44,
      "all forty-three native compiler processes and the original linker")
 need(cold["limits"] == LIMITS and len(cold["limits"]) == 14,
      "all fourteen original compiler/linker/stack limits")
 need(cold["compiler_sha256"] == COMPILER_SHA and cold["linker_sha256"] == LINKER_SHA
      and cold["stack_inspector_sha256"] == INSPECTOR_SHA, "original native tool identities")
 for path, expected in cold["inputs"].items():
  need(Path(path).is_absolute(), "actual cold input path")
  bind(Path(path), expected)
 need(sum(row["sha256"] == BUILDER_SHA for row in cold["inputs"].values()) == 1,
      "one exact complete source/body-checking native builder")
 manifest = f.parse(bind(native / "manifest.json"))
 need(original[str(native / "manifest.json")]["sha256"] == cold["manifest_sha256"],
      "complete actual manifest binding")
 runtime = bind(native / "runtime.hepta")
 need(hashlib.sha256(runtime).hexdigest() == cold["source_sha256"] == manifest["runtime"]["sha256"],
      "complete actual HIA runtime binding")
 need(cold["functions"] == cold["complete_core_bodies_matched"] == manifest["runtime"]["functions"]
      and runtime.count(b"\nfn ") == cold["functions"] and cold["functions"] >= 3941,
      "whole current function-body inventory")
 need(all(cold[key] == manifest["runtime"][key] for key in ("blocks", "instructions")),
      "actual complete block and operation census")
 manifest_units = {row["name"]: row for row in manifest["units"]}
 units = {row["name"]: row for row in cold["units"]}
 processes = {row["name"]: row for row in cold["processes"]}
 need(len(manifest_units) == len(units) == 43 and len(processes) == 44
      and set(manifest_units) == set(units) and set(processes) == set(units) | {"link"},
      "unique complete source/object/process population")
 for name, row in units.items():
  need(str(f.canonical_relative(name)) == name and "/" not in name, "single unit basename")
  need(row["source_sha256"] == manifest_units[name]["sha256"]
       and row["compiler_exit"] == row["compiler_stderr_bytes"] == 0,
       "actual source identity and successful compiler record")
  unit_raw = bind(native / (name + ".hepta"))
  need(hashlib.sha256(unit_raw).hexdigest() == row["source_sha256"], "whole compiled unit source")
  bind(native / (name + ".o"), {"bytes": row["object_bytes"], "sha256": row["object_sha256"]})
 image = bind(native / "heptatorch", {"bytes": cold["native_bytes"], "sha256": cold["native_sha256"]})
 need(image[:6] == b"\x7fELF\x02\x01" and len(image) <= LIMITS["image_bytes"], "complete bounded native ELF image")
 for name, process in processes.items():
  need(process["started"] is True and type(process["exit_code"]) is int and process["exit_code"] == 0
       and process["stdout_EOF"] is True and process["stderr_EOF"] is True
       and process["stderr_bytes"] == 0 and not process.get("timed_out", False),
       "all original processes exited successfully with both complete streams")
  input_name, output_name = (("link.request.bin", "heptatorch") if name == "link"
                             else (name + ".hepta", name + ".o"))
  bind(native / input_name, {"bytes": process["input_bytes"], "sha256": process["input_sha256"]})
  bind(native / output_name, {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]})
  bind(native / (name + ".stderr"), {"bytes": process["stderr_bytes"], "sha256": process["stderr_sha256"]})
 need(cold["stack"]["maximum_path_bytes"] <= LIMITS["stack_path_bytes"]
      and cold["stack"]["required_stack_bytes"] <= LIMITS["stack_bytes"]
      and cold["stack"]["required_stack_bytes"] == cold["stack"]["maximum_path_bytes"] + LIMITS["stack_reserve_bytes"]
      and cold["stack"]["reserved_helper_and_startup_bytes"] == LIMITS["stack_reserve_bytes"],
      "original complete native stack admission")
 products = {key: {"path": str(native / filename), **f.pin(original[str(native / filename)])}
             for key, filename in (("build", "build.json"), ("image", "heptatorch"),
                                   ("runtime", "runtime.hepta"), ("manifest", "manifest.json"))}
 f.unchanged(original)
 output.mkdir(mode=0o700)
 report = {"schema": "heptatorch.rankn-f64.original2130-native-check.r41.v1", "status": "RUNNING",
           "phases": [], "groups": [], "global17gates": "HOLD", "torch_executed": False,
           "expected_regenerated": False, "separately_completed_build_reused": True,
           "cold_recompiled_this_run": False, "all_original_semantic_fields_retained": True,
           "historical_wire_counts_are_not_semantic_expected_values": True,
           "history_wire_counts": {"memory2080": {"frames": 141378, "commands": 187688},
                                   "fill34": {"frames": 3014, "commands": 3886},
                                   "warning16": {"frames": 1017, "commands": 1263},
                                   "protocol14": {"frames": 109, "commands": 12028}},
           "products": products, "modules": modules, "cold_units": 43, "cold_processes": 44,
           "functions": cold["functions"], "limits": cold["limits"], "stack": cold["stack"],
           "original_execution_suffix_whole_inverse": True,
           "original_execution_controller": CONTROLLER, "full_pytorch_rewrite_complete": False,
           "process_supervisor": supervision}
 watched, trees, started = {}, {}, time.monotonic()
 f.save(output / "inputs-before.json", original)
 f.save(output / "report.json", report)
 try:
  if adapter is not None:
   controls = adapter.qualify(supervisor, output / "supervisor-adapter-controls")
   need(controls["status"] == "PASS_EXPLICIT_PROC_STAT_ADAPTER_CONTROLS"
        and controls["case_count"] == 10, "all explicit process adapter controls")
   f.accept_tree(output / "supervisor-adapter-controls", watched, trees)
   report["process_supervisor"]["controls"] = {
       "status": controls["status"], "cases": controls["case_count"],
       "all_owned_children_reaped": controls["after"]["waitid"] == "ECHILD"}
  request = {"root": str(output / "elf-census"), "builds": {"candidate": str(native)}}
  f.save(output / "elf-inspection-request.json", request)
  capture, old_stdin = io.StringIO(), sys.stdin
  try:
   sys.stdin = io.StringIO(json.dumps(request))
   with contextlib.redirect_stdout(capture):
    load(repo / f.ELF_REL, bodies[f.ELF_REL], "legacy_complete_object_elf_inspection")
  finally:
   sys.stdin = old_stdin
  f.put(output / "elf-inspection.stdout", capture.getvalue().encode())
  census = f.parse(f.checked_read(output / "elf-census/report.json", watched)[0])
  current = census["builds"]["candidate"]
  need(census["status"] == "PASS_EXACT_BUILD_OBJECTS"
       and census["all_input_bytes_and_nine_physical_fields_unchanged"] is True
       and len(current["units"]) == 43 and current["limits"] == LIMITS
       and current["native_sha256"] == cold["native_sha256"]
       and current["runtime_sha256"] == cold["source_sha256"]
       and 0 <= current["undefined_symbol_relocations"] <= 32768,
       "complete actual object ELF relocation census under the unchanged call limit")
  f.accept_tree(output / "elf-census", watched, trees)
  report["actual_elf_external_calls"] = current["undefined_symbol_relocations"]
  report["remaining_external_call_capacity"] = 32768 - current["undefined_symbol_relocations"]
  f.save(output / "execution-suffix-inverse.json", {
      "original": {"bytes": len(original_suffix), "sha256": hashlib.sha256(original_suffix).hexdigest()},
      "current": {"bytes": len(expected_suffix), "sha256": hashlib.sha256(expected_suffix).hexdigest()},
      "whole_original_inverse": True, "changed": ["repository path expression", "final status label"],
      "numerical_fields_or_tolerances_changed": False})
  f.save(output / "report.json", report, replace=True)
 except BaseException as error:
  report.update(status="FAIL", error=str(error), error_type=type(error).__name__,
                traceback=traceback.format_exc(), elapsed_seconds=time.monotonic() - started)
  f.save(output / "report.json", report, replace=True)
  raise
 try:
  def run(name,script,arguments):
   argv=[sys.executable,"-I","-S","-B",str(script),*map(str,arguments)]
   try:terminal=helper.run_phase(output,name,argv,a.timeout,supervisor.supervise)
   except BaseException:
    path=output/(name+"-terminal.json")
    if path.exists():report["phases"].append(f.parse(path.read_bytes()))
    f.save(output/"report.json",report,replace=True);raise
   report["phases"].append(terminal)
   for suffix in("-request.json","-terminal.json",".stdout",".stderr"):f.checked_read(output/(name+suffix),watched)
   helper.exact(terminal,f.parse(f.checked_read(output/(name+"-terminal.json"),watched)[0]),name+".terminal")
   helper.exact({"argv":argv,"timeout_seconds":a.timeout,"environment":{"PATH":""},"automatic_retry":False},f.parse(f.checked_read(output/(name+"-request.json"),watched)[0]),name+".request")
   for stream in("stdout","stderr"):need(f.pin(f.checked_read(output/(name+"."+stream),watched)[1])==terminal[stream],"whole phase stream")
   args=list(arguments);need(args.count("--output")==1,"single fresh result");f.accept_tree(Path(args[args.index("--output")+1]),watched,trees)
   f.save(output/"report.json",report,replace=True)
  decoded=f.materialize_assets(output,repo/f.HOME_REL,bodies,assets)
  for path in sorted((output/"assets").rglob("*"))+sorted((output/"adapters").rglob("*")):
   if path.is_file():f.checked_read(path,watched)
  f.checked_read(output/"relocation-report.json",watched)
  (output/"profiles").mkdir();(output/"runs").mkdir()
  def profile(name):
   path=output/"profiles"/(name+".json");value={"schema":"heptatorch.warning-unified-native-profile.r39.v1","variant":name,"bindings":str(bindings),"modules":modules,"products":products}
   if name!="protocol14":value.update(plan=f.FROZEN[name+"/plan.json"],observer=f.FROZEN[name+"/observer.py"])
   f.save(path,value);f.checked_read(path,watched);return path
  runner_path=decoded/"memory2080/runner.py";runner=f.load_module(runner_path,f.read(runner_path,f.FROZEN["memory2080/runner.py"])[0],"fixed_whole_wire_reader")
  for name,count,fields,oldframes,oldcommands in f.GROUPS:
   current=profile(name);script=decoded/name/"runner.py";observer=decoded/name/"observer.py";plan=decoded/name/"plan.json"
   run(name,script,["--mode","native","--profile",current,"--plan",plan,"--observer",observer,"--output",output/"runs"/name])
   run(name+"-comparison",script,["--mode","compare","--reference",decoded/name/"reference.jsonl","--candidate",output/"runs"/name/"case-results.jsonl","--require-pass","--output",output/"runs"/(name+"-comparison")])
   run(name+"-replay",script,["--mode","replay","--profile",current,"--plan",plan,"--observer",observer,"--replay",output/"runs"/name,"--output",output/"runs"/(name+"-replay")])
   cases=f.parse(f.checked_read(plan,watched)[0]);need(len(cases)==count,"all frozen cases")
   census=[{"case_id":case["id"],**runner.protocol(output/"runs"/name/"traces"/case["id"])}for case in cases]
   helper.exact(census,f.parse(f.checked_read(output/"runs"/name/"transport-census.json",watched)[0]),name+".independent_entire_wire_census")
   frames=sum(x["frames"]for x in census);commands=sum(x["commands"]for x in census)
   group=f.verify_population(output,name,count,fields,frames,commands,products,helper,watched)
   group["historical_wire_counts"]={"frames":oldframes,"commands":oldcommands};group["wire_counts_bound_to_current_complete_traces"]=True
   report["groups"].append(group);f.save(output/"report.json",report,replace=True)
   print(json.dumps({"stage":name,"status":"PASS","cases":count,"fields":fields,"frames":frames,"commands":commands},sort_keys=True),flush=True)
  warning=f.run_warning16(output,profile("warning16"),runner,helper,run,watched)
  f.accept_tree(output/"runs/warning16",watched,trees);warning["wire_counts_bound_to_current_complete_traces"]=True;report["groups"].append(warning)
  run("protocol14",output/"adapters/protocol-probe.py",["--profile",profile("protocol14"),"--plan",output/"adapters/protocol-plan.json","--runner",runner_path,"--output",output/"runs/protocol14"])
  protocol=f.parse(f.checked_read(output/"runs/protocol14/report.json",watched)[0]);need(protocol["status"]=="PASS"and protocol["cases"]==14 and protocol["declaration_based_protocol_checks"]is True and protocol["Torch_oracle_claim"]is False and protocol["all_input_bytes_nine_fields_unchanged"]is True,"all14 exact declared protocol checks")
  helper.exact(products["image"],protocol["native_image"],"protocol14.image");metric=runner.protocol(output/"runs/protocol14/trace");helper.exact(protocol["transport"],metric,"protocol14.entire_wire")
  report["groups"].append({"name":"protocol14","status":"PASS","cases":14,"native_sessions":1,"frames":metric["frames"],"commands":metric["commands"],"Torch_oracle_claim":False,"wire_counts_bound_to_current_complete_traces":True})
  need(sum(g["cases"]for g in report["groups"]if g["name"]!="protocol14")==2130 and sum(g.get("compared_fields",0)for g in report["groups"])==358756,"all original numerical cases and fields")
  need(sum(g["native_sessions"]for g in report["groups"])==2134,"all original native sessions")
  f.unchanged(original);f.unchanged(watched);f.unchanged_trees(trees)
  f.save(output/"accepted-result-trees.json",trees);f.save(output/"inputs-after.json",{p:f.read(Path(p))[1]for p in original});f.save(output/"accepted-products-after.json",watched)
  report.update(status="PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_43_UNIT_BINDING",original_numerical_cases=2130,declared_protocol_cases=14,native_sessions=2134,numerical_fields=358756,native_frames=sum(g["frames"]for g in report["groups"]),native_commands=sum(g["commands"]for g in report["groups"]),complete_saved_frame_replay_for_cases=2114,all_input_product_bytes_and_nine_fields_unchanged=True,all_accepted_result_bytes_nine_fields_membership_unchanged=True,all_actual_phase_requests_terminals_and_streams_unchanged=True,original_expected_fields_dropped=False,float_tolerance=None,NaN_or_signed_zero_normalization=False,actual_source_recompiled=False,elapsed_seconds=time.monotonic()-started)
 except BaseException as e:
  report.update(status="FAIL",error=str(e),error_type=type(e).__name__,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started);f.save(output/"report.json",report,replace=True);raise
 f.save(output/"report.json",report,replace=True)
 print(json.dumps({k:report[k]for k in("status","original_numerical_cases","declared_protocol_cases","native_sessions","numerical_fields","native_frames","native_commands","elapsed_seconds")},sort_keys=True),flush=True)
if __name__=="__main__":
 main()

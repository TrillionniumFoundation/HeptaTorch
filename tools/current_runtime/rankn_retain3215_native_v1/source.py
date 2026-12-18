"""Admit fixed retained3215 source with the original partition producer and scoped3215 checks."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "56fa893ae88835a6adbebb3d5be32a05245c5b7a96b31a8ceebb97ac31f48f13":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save



def originals(inputs, base, contract):
    path = "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"
    old = inputs.module(base / path, "public32_fixed_original_cold_checks", contract["base_inputs"][path])
    scoped = inputs.module(HERE / "scoped_checks.py", "retained3215_explicit_partition_checks",
                           contract["local_inputs"]["scoped_checks.py"])
    document = decode(inputs.read(HERE / "source-derivations.json",
                                  contract["local_inputs"]["source-derivations.json"]))
    old = scoped.bind(old, inputs.read(base / path, contract["base_inputs"][path]),
                      contract, document["partition_check"])
    supervisor_path = "tests/current_runtime_process.py"
    supervisor = inputs.module(base / supervisor_path, "public32_fixed_original_supervisor",
                               contract["base_inputs"][supervisor_path])
    need(old.ROOT == base and old.PARTITION ==
         "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
         and old.RNG == "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
         and old.OWNERS == "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
         "complete original fixed source paths and separate support modules")
    return old, supervisor


def partition_command(old, candidate, destination, contract):
    return [sys.executable, "-I", "-S", "-B", str(old.relative(old.PARTITION)),
            "--runtime", str(candidate), "--rng", str(old.relative(old.RNG)),
            "--owners", str(old.relative(old.OWNERS)), "--name", contract["partition_name"],
            "--prefix", contract["partition_prefix"], "--output", str(destination)]


def plan_proof(plan):
    runtime = plan["manifest"]["runtime"]
    summary = dict(source_sha256=runtime["sha256"], functions=runtime["functions"],
                   blocks=runtime["blocks"], instructions=runtime["instructions"],
                   units_planned=plan["units_planned"], complete_core_bodies_matched=plan["complete_function_count"],
                   global_exports=plan["global_exports"], module_dependencies=plan["module_dependencies"])
    return dict(complete_partition=dict(current=dict(complete_manifest=plan["manifest"],
                complete_original_source_check=summary, units=plan["unit_roster"])))


def recipe_plan(recipe):
    return dict(initial=identity(recipe["initial"]), name=recipe["source_case"]["name"],
                public_frames=len(recipe["frames"]), source_entry_attempts=recipe["source_attempts"],
                source_owner_phases=recipe["source_owner_phases"],
                complete_public_frames=[dict(label=row["label"], request=identity(row["request"]),
                    response=identity(row["response"]), before=row["before"], owner=identity(row["owner"]),
                    complete_source_attempts=[dict(metadata=entry["metadata"],
                        clone=identity(entry["complete_clone"]), trial=identity(entry["complete_trial"]),
                        entry_response=identity(entry["complete_entry_response"]))
                        for entry in row["source_attempts"]]) for row in recipe["frames"]])


def published_plan(inputs, contract):
    path = contract["source_plan_path"]
    raw = inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path])
    plan = decode(raw)
    need(plan["source"] == common.SOURCE and plan["complete_function_count"] == 3215
         and plan["units_planned"] == 60 and plan["native_executed"] is False
         and plan["Python_executed"] is False, "whole original hosted proposal is source-only")
    return raw, plan


def literal_source(inputs, contract):
    path = contract["source_index_path"]
    index = decode(inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path]))
    need(index["schema"] == "heptatorch.rankn-retain3215.literal-source-index.v1"
         and index["source"] == dict(common.SOURCE, functions=3215)
         and index["join"] == "concatenate raw UTF-8 part bytes in listed order without separators"
         and index["program_header"] == "hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
         and index["production"] == "HOLD" and index["native_executed"] is False
         and index["current3390_integrated"] is False, "entire published exact source index")
    directory = str(Path(path).parent)
    rows = [dict(row, path=directory + "/" + row["path"]) for row in index["parts"]]
    need(rows == contract["literal_parts"] and len(rows) == 4,
         "all four literal parts exactly follow the published complete-source index")
    parts = [inputs.read(common.relative(common.ROOT, row["path"]),
                         {key: row[key] for key in ("bytes", "sha256")}) for row in rows]
    raw = b"".join(parts)
    need(identity(raw) == common.SOURCE, "entire fixed literal current source")
    return raw


def fixture_bundle(inputs, contract):
    fixtures = inputs.module(HERE / "fixtures.py", "retained3215_original_initialization_fixture",
                             contract["local_inputs"]["fixtures.py"])
    cases = inputs.module(HERE / "cases.py", "retained3215_complete_public_case_decoder",
                          contract["local_inputs"]["cases.py"])
    initial_row = contract["initialization"]
    initialized = fixtures.initialization(decode(inputs.read(
        common.relative(common.ROOT, initial_row["path"]), initial_row["identity"])))
    path = contract["case_index_path"]
    index = decode(inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path]))
    need(index["schema"] == "heptatorch.rankn-retain3215.complete-six-case-index.v1"
         and index["source"] == common.SOURCE and index["initial"] == common.INITIAL
         and len(index["cases"]) == len(contract["cases"]) == 6
         and [dict(path=row["path"], identity=row["identity"], profile=row["profile"])
              for row in contract["cases"]] == index["cases"]
         and len({row["path"] for row in contract["cases"]}) == 6,
         "entire fixed six-case retained3215 source population")
    recipes = []
    for row in contract["cases"]:
        packet = inputs.read(common.relative(common.ROOT, row["path"]), row["identity"])
        recipe = cases.source_recipe(packet, initialized["initial"], row["profile"])
        need(recipe_plan(recipe) == row["complete_plan"],
             "every complete retained public frame, original entry trial and Owner prediction")
        recipes.append(recipe)
    need(sum(len(row["frames"]) for row in recipes) == 521
         and sum(row["source_attempts"] for row in recipes) == 527
         and sum(row["source_owner_phases"] for row in recipes) == 521,
         "complete retained source populations; internal growth trials are not extra public requests")
    return initialized, recipes



def preflight_interfaces(inputs, base, contract, partition_binding):
    import ast
    need(partition_binding["schema"] == "heptatorch.rankn-retain3215.scoped-original-partition-binding.v1"
         and partition_binding["fixed_source"] == common.SOURCE
         and partition_binding["functions"] == 3215
         and partition_binding["original_units"] == 55 and partition_binding["current_units"] == 60
         and partition_binding["original55_module_unchanged"] is True
         and partition_binding["original55_namespace_unchanged"] is True
         and partition_binding["all_other_original_partition_predicates_preserved"] is True,
         "entire dedicated3215 original partition-check binding")
    document = decode(inputs.read(HERE / "source-derivations.json",
                                  contract["local_inputs"]["source-derivations.json"]))
    need(document["schema"] == "heptatorch.rankn-retain3215.complete-original-native-interface-derivations.v1",
         "complete original interface derivation schema")
    transport = document["transport"]
    original = inputs.read(base / transport["original_path"], contract["base_inputs"][transport["original_path"]])
    current = inputs.read(HERE / transport["receiving_file"], contract["local_inputs"][transport["receiving_file"]])
    need(original == transport["complete_original_source"].encode("ascii")
         and current == transport["complete_derived_source"].encode("ascii")
         and common.apply_edits(original, transport["ledger"]) == current,
         "entire original Owner transport and both whole source inverses")
    cold = document["cold_native_pair"]
    old_raw = inputs.read(base / cold["original_path"], contract["base_inputs"][cold["original_path"]])
    new_raw = inputs.read(HERE / cold["receiving_file"], contract["local_inputs"][cold["receiving_file"]])
    for raw, expected in ((old_raw, cold["complete_original_body"]), (new_raw, cold["complete_derived_body"])):
        text = raw.decode("ascii")
        nodes = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)
                 and node.name == cold["function"]]
        need(len(nodes) == 1 and text.count(expected) == 1
             and ast.get_source_segment(text, nodes[0]) == expected.rstrip("\n"),
             "unique entire original/current Python native_pair function")
    need(common.apply_edits(cold["complete_original_body"].encode("ascii"), cold["ledger"]) ==
         cold["complete_derived_body"].encode("ascii"), "all original double-cold predicates and both whole inverses")
    builder = document["native_builder"]
    path = builder["original_image16_wrapper"]
    module = inputs.module(base / path, "public32_source_original_image16_wrapper", contract["base_inputs"][path])
    implementation, derived, parent_proof = module.module()
    need(derived == builder["complete_original_image16_source"].encode("ascii")
         and implementation.LIMITS == contract["limits"]
         and implementation.COMPILER == contract["compiler"]["sha256"]
         and implementation.LINKER == contract["linker"]["sha256"],
         "entire original image16 builder and every unchanged native bound")
    ledger_path = builder["ledger_file"]
    ledger = decode(inputs.read(HERE / ledger_path, contract["local_inputs"][ledger_path]))
    recorded = common.apply_edits(derived, ledger)
    need(recorded == builder["complete_recorded_source"].encode("ascii")
         and identity(recorded) == builder["recorded"] == contract["recorded_builder"],
         "complete argument-recording builder and both whole inverses")
    compile(recorded, "complete-derived-original-native-builder", "exec", dont_inherit=True, optimize=0)
    compiled = {}
    for name, expected in sorted(contract["local_inputs"].items()):
        if name.endswith(".py"):
            raw = inputs.read(HERE / name, expected)
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            compiled[name] = identity(raw)
    return dict(transport=identity(current), double_cold_function=identity(cold["complete_derived_body"].encode("ascii")),
                complete_scoped_partition_check=partition_binding,
                original_image16_derivation=parent_proof, recorded_builder=identity(recorded),
                all_whole_source_inverses=True, complete_local_Python_sources_compiled=compiled,
                compiler_executed=False, native_application_executed=False)


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    old, supervisor = originals(inputs, base, contract)
    partition = inputs.module(old.relative(old.PARTITION), "public32_fixed_original_partition",
                              contract["base_inputs"][old.PARTITION])
    need(partition.build.LIMITS == contract["source_partition_limits"],
         "all original source partition, object, link and stack limits")
    receiving_interfaces = preflight_interfaces(inputs, base, contract, old.retained3215_partition_check_binding)
    plan_raw, plan = published_plan(inputs, contract)
    candidate_raw = literal_source(inputs, contract)
    rng = inputs.read(old.relative(old.RNG), contract["base_inputs"][old.RNG])
    owners = inputs.read(old.relative(old.OWNERS), contract["base_inputs"][old.OWNERS])
    units = partition.partition(candidate_raw, rng, owners, contract["partition_prefix"])
    parsed = partition.build.parse_source(candidate_raw)
    need(parsed["functions"] == 3215 and len(units) == 60
         and [name for name, _ in units] == [row["name"] for row in plan["unit_roster"]],
         "whole original Python parser and partition over every current function")
    for (name, raw), row in zip(units, plan["unit_roster"]):
        need(identity(raw) == row["source"], "whole original Python unit bytes equal frozen proposal: " + name)
    candidate = output / "composed/aggregate.hepta"
    common.write_new(candidate, candidate_raw)
    directory = output / "processes/original-partition"
    directory.mkdir(parents=True)
    source = output / "source"
    command = partition_command(old, candidate, source, contract)
    receipt = supervisor.execute(command, directory, contract["outer_phase_timeout_seconds"], cwd=base)
    old.check_receipt(receipt, directory)
    need(receipt["argv"] == command and receipt["timeout_seconds"] ==
         contract["outer_phase_timeout_seconds"] == 1800, "actual source producer argv and unchanged timeout")
    proof = plan_proof(plan)
    old.check_partition(source, contract, proof, candidate)
    need(read(source / "manifest.json")[0] == plan["manifest_raw"].encode(),
         "entire exact original Python manifest bytes")
    for name, raw in units:
        need(read(source / "units" / (name + ".hepta"))[0] == raw,
             "each complete actual CLI unit equals independent original Python partition bytes")
    initialized, decoded_recipes = fixture_bundle(inputs, contract)
    recipes = [dict(path=row["path"], identity=row["identity"], complete_plan=recipe_plan(recipe))
               for row, recipe in zip(contract["cases"], decoded_recipes)]
    control_row = contract["cases"][2]
    decoder = inputs.module(HERE / "cases.py", "retained3215_actual_source_controls_decoder",
                            contract["local_inputs"]["cases.py"])
    controls = inputs.module(HERE / "case_controls.py", "retained3215_actual_source_controls",
                             contract["local_inputs"]["case_controls.py"])
    control_packet = inputs.read(common.relative(common.ROOT, control_row["path"]), control_row["identity"])
    control_report = controls.replay_decoder_controls(
        decoder, control_packet, initialized["initial"], control_row["profile"])
    need(control_report["status"] == "PASS_FINITE_DECODER_CONTROLS_ONLY"
         and control_report["source_report"] == control_row["identity"]
         and control_report["profile"] == control_row["profile"]
         and control_report["native_executed"] is False
         and control_report["original_HIA_reexecuted"] is False
         and control_report["positive_controls"] and control_report["refusal_controls"]
         and all(row["passed"] is True for row in control_report["positive_controls"])
         and all(row["rejected"] is True for row in control_report["refusal_controls"]),
         "complete original Python decoder controls")
    save(output / "decoder-controls.json", control_report)
    control_raw = read(output / "decoder-controls.json")[0]
    generated = {}
    for path in [candidate, source / "runtime.hepta", source / "manifest.json", source / "partition.json",
                 output / "decoder-controls.json"]:
        generated[str(path)] = read(path)[1]
    for name, _ in units:
        path = source / "units" / (name + ".hepta")
        generated[str(path)] = read(path)[1]
    report = dict(schema="heptatorch.rankn-retain3215.literal-source-admission.v1",
        status="PASS_COMPLETE_RETAINED3215_LITERAL_SOURCE_ADMISSION_ONLY",
        candidate=common.SOURCE, source_plan=identity(plan_raw), complete_generated_files=generated,
        complete_receiving_interfaces=receiving_interfaces,
        complete_decoder_controls=identity(control_raw),
        complete_fixture_plans=recipes, initialization=dict(source_packet=contract["initialization"],
            initial=identity(initialized["initial"]), request=identity(initialized["request"]),
            response=identity(initialized["response"]), injected_owner_bytes=False),
        original_partition=dict(argv=command, directory=str(directory), receipt=receipt),
        complete_original_source_check=proof["complete_partition"]["current"]["complete_original_source_check"],
        complete_fixed_inputs=inputs.finish(), all_fixed_inputs_unchanged=True,
        original_python_partition_executed=True, literal_constructor_reexecuted=False,
        model_external_support_appended=False, native_executed=False, Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    save(output / "result.json", report)
    return report


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    old, _ = originals(inputs, base, contract)
    report_raw, report_fact = read(admission / "result.json")
    report = decode(report_raw)
    need(report["schema"] == "heptatorch.rankn-retain3215.literal-source-admission.v1"
         and report["status"] == "PASS_COMPLETE_RETAINED3215_LITERAL_SOURCE_ADMISSION_ONLY"
         and report["candidate"] == common.SOURCE and report["original_python_partition_executed"] is True
         and report["all_fixed_inputs_unchanged"] is True
         and report["complete_fixed_inputs"] == inputs.finish()
         and report["native_executed"] is False and report["model_external_support_appended"] is False,
         "whole same-filesystem actual source admission before native compilation")
    receiving_interfaces = preflight_interfaces(inputs, base, contract, old.retained3215_partition_check_binding)
    need(report["complete_receiving_interfaces"] == receiving_interfaces,
         "all whole original interface derivations remain exactly bound")
    plan_raw, plan = published_plan(inputs, contract)
    initialized, recipes = fixture_bundle(inputs, contract)
    need(report["complete_fixture_plans"] ==
         [dict(path=row["path"], identity=row["identity"], complete_plan=recipe_plan(recipe))
          for row, recipe in zip(contract["cases"], recipes)]
         and report["initialization"] == dict(source_packet=contract["initialization"],
             initial=identity(initialized["initial"]), request=identity(initialized["request"]),
             response=identity(initialized["response"]), injected_owner_bytes=False),
         "all whole source fixture plans and unchanged original empty initialization")
    proof = plan_proof(plan)
    need(report["source_plan"] == identity(plan_raw) and report["complete_original_source_check"] ==
         proof["complete_partition"]["current"]["complete_original_source_check"],
         "entire original source admission summary")
    candidate = admission / "composed/aggregate.hepta"
    command = partition_command(old, candidate, admission / "source", contract)
    original = report["original_partition"]
    need(original["argv"] == original["receipt"]["argv"] == command
         and original["receipt"]["timeout_seconds"] == 1800
         and original["directory"] == str(admission / "processes/original-partition"),
         "entire actual original source producer and exact retained receipt")
    old.check_receipt(original["receipt"], Path(original["directory"]))
    old.check_partition(admission / "source", contract, proof, candidate)
    generated = report["complete_generated_files"]
    control_raw = read(admission / "decoder-controls.json")[0]
    control_report = decode(control_raw)
    need(identity(control_raw) == report["complete_decoder_controls"]
         and control_report["status"] == "PASS_FINITE_DECODER_CONTROLS_ONLY"
         and control_report["source_report"] == contract["cases"][2]["identity"]
         and control_report["profile"] == contract["cases"][2]["profile"]
         and control_report["native_executed"] is False,
         "whole actual source decoder control report remains bound")
    expected_paths = {str(candidate), str(admission / "source/runtime.hepta"),
                      str(admission / "source/manifest.json"), str(admission / "source/partition.json"),
                      str(admission / "decoder-controls.json")}
    expected_paths.update(str(admission / "source" / row["path"]) for row in plan["unit_roster"])
    need(set(generated) == expected_paths, "exact complete generated source file population")
    for name, fact in generated.items():
        need(read(name)[1] == fact, "whole physical admitted source unchanged: " + name)
    need(read(candidate)[0] == literal_source(inputs, contract), "whole bound current candidate")
    inputs.finish()
    binding = dict(report=identity(report_raw), report_file=report_fact,
                   complete_generated_files=generated, source_plan=identity(plan_raw),
                   complete_fixture_plans=report["complete_fixture_plans"],
                   complete_receiving_interfaces=receiving_interfaces,
                   complete_decoder_controls=report["complete_decoder_controls"])
    return proof, binding

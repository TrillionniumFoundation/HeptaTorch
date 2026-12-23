#!/usr/bin/env python3
"""Original command, allocation and constructor domains in the physical972 build.

Every actual-body predicate receives the physical972 source. Complete older
source proofs are retained under explicit historical labels; none admits an
older image or transfers a numerical result to the actual build.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = HERE.parents[2]
RUNTIME_SHA = "7763070f7f0992e4fec0af6095b0378d51141aeacebe8d5230fd40ec3589b6fa"
COMMAND_READER_SHA = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
FE_READER_SHA = "82deed4509ad86400edb7bd4b8b6d843080b0d57c363d69409ca540604a732ac"
CONSTRUCTOR_READER_SHA = "e26d967ee0b7ee1c1c5d9fec9147b44c9e5d13ab88d66301aada5760b54ab99d"
SOURCE = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE = "ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
BUILD = "15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"


def need(value, message):
    if not value:
        raise ValueError("actual972 original-domain admission: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, bind, expected, name):
    raw = bind(Path(path), expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def runtime(bind):
    need(not sys.flags.optimize, "all original assertions remain enabled")
    module = load(HERE / "runtime.py", bind, RUNTIME_SHA, "actual972_original_domain_runtime")
    module.configuration(bind)
    return module


def source_inverse(canonical, inverse):
    current = inverse["actual972_component_inverse"]
    old = inverse["historical933_to800_inverse"]
    need(sha(canonical) == CANONICAL
         and inverse["actual_source_sha256"] == SOURCE
         and inverse["actual_functions"] == 972 and inverse["actual_units"] == 21
         and inverse["whole_actual972_to_original800_source_chain_verified"] is True
         and current["source_sha256"] == SOURCE and current["functions"] == 972
         and current["complete_source_inverse_chain_verified"] is True
         and current["complete_fixed858_to972_source_chain_verified"] is True
         and old["canonical_source_sha256"] == CANONICAL
         and old["canonical_functions"] == 800 and old["functions"] == 933
         and old["all_definitions_and_order_accounted_for"] is True
         and old["whole_round_trip_exact"] is old["whole_source_inverse_exact"] is True
         and old["source_lineage_only"] is True
         and inverse["historical_native_PASS_transferred"] is False
         and inverse["numerical_qualification_transferred"] is False,
         "entire actual972-to933-to800 source chain and explicit historical scope")
    # These compatibility fields describe the complete new chain. The old
    # 933 proof remains labelled and nested, never substituted for this result.
    return dict(inverse, source_sha256=SOURCE, canonical_source_sha256=CANONICAL,
                functions=972, canonical_functions=800,
                all_definitions_and_order_accounted_for=True,
                whole_round_trip_exact=True, whole_source_inverse_exact=True,
                source_lineage_only=True, native_execution_performed=False)


def context(bind, directory=None):
    rt = runtime(bind)
    profile = rt.profile(bind)
    actual_directory = Path(profile["build_directory"])
    need(directory is None or Path(directory).resolve(strict=True) == actual_directory,
         "caller names the declared physical972 build")
    inputs = types.SimpleNamespace(bind=bind)
    built, reader_derivation = rt.bind_actual_build(actual_directory, inputs)
    source = bind(actual_directory / "runtime.hepta", SOURCE)
    canonical, inverse = rt.source_ancestry(source, inputs)
    inverse = source_inverse(canonical, inverse)
    need(json.loads(bind(actual_directory / "build.json", BUILD)) == built
         and (built["source_sha256"], built["native_sha256"], built["functions"],
              built["units_planned"], built["complete_core_bodies_matched"])
         == (SOURCE, IMAGE, 972, 21, 972)
         and len(built["units"]) == 21 and len(built["processes"]) == 22
         and [row["name"] for row in built["units"]] == profile["object_order"]
         and {row["name"]: row["object_sha256"] for row in built["units"]} == profile["object_sha256"],
         "complete actual972 source, all21 objects and all22 physical compiler/link processes")
    bind(actual_directory / "heptatorch", IMAGE)
    return types.SimpleNamespace(runtime=rt, profile=profile, directory=actual_directory,
        built=built, source=source, canonical=canonical, inverse=inverse,
        build_reader_derivation=reader_derivation)


def command_reader(bind):
    path = RUNTIME / "canonical933_admission/command_routes.py"
    raw = bind(path, COMMAND_READER_SHA)
    source = raw.decode("utf-8")
    tree = ast.parse(source)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name == "command_guard"]
    need(len(functions) == 1, "one complete original command guard reader")
    old_function = ast.get_source_segment(source, functions[0])
    before = "native_parameterized_leaky_unary"
    after = "native_parameterized_threshold_unary"
    need(old_function.count(before) == 3 and after not in old_function,
         "exact three literals name the old unary hook")
    new_function = old_function.replace(before, after)
    need(source.count(old_function) == 1, "unique complete guard function")
    derived = source.replace(old_function, new_function, 1)
    need(derived.count(new_function) == 1
         and derived.replace(new_function, old_function, 1).encode() == raw,
         "whole original command reader is recovered by exact inverse")
    # The guard itself still excludes opcode3 in both original request domains.
    # Its block inventory, read-only dispatch, arguments, domains and all other
    # full-body inverses remain exactly the original implementation.
    module = types.ModuleType("explicit_actual972_command_reader")
    module.__file__ = str(path)
    exec(compile(derived, str(HERE / "explicit-command-reader.py"), "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    proof = dict(schema="heptatorch.canonical972.command-reader-derivation.v1",
        original_sha256=sha(raw), derived_sha256=sha(derived.encode()),
        function="command_guard", literal_before=before, literal_after=after,
        replacement_occurrences=3, whole_file_inverse_exact=True,
        original_domains_exclude_unary_opcode=3,
        numerical_or_resource_predicates_modified=False)
    return module, proof


def route_proof(ctx, reader, derivation, group):
    result = reader.prove_routes(ctx.source, ctx.canonical, group)
    need(result["source_sha256"] == SOURCE and result["functions"] == 972
         and result["command_guard"]["original_request_domain_excludes_unary_opcode"] == 3
         and result["historical_body_substituted_for_actual_body"] is False,
         "original guard prover inspected physical972 bodies and preserved its request domain")
    result.update(actual_current_source_inverse=ctx.inverse,
                  actual_build_sha256=BUILD, actual_native_sha256=IMAGE,
                  actual_units=21, complete_actual_build_admitted=True,
                  command_reader_derivation=derivation)
    return result


def original_command_route(bind, group):
    ctx = context(bind)
    reader, derivation = command_reader(bind)
    return route_proof(ctx, reader, derivation, group)


def resource_original_domain(bind):
    ctx = context(bind)
    reader, derivation = command_reader(bind)
    actual, historical = reader.functions(ctx.source), reader.functions(ctx.canonical)
    helper_path = RUNTIME / "fusion_resource_transition.py"
    helper = load(helper_path, bind, None, "original800_resource_source_obligations")
    historical_proof = helper.prove(ctx.canonical, bind)
    route = route_proof(ctx, reader, derivation, "resource7")
    owner = reader.original_owner_offset_path(actual, historical)
    binary = reader.resource_binary_path(actual, historical)
    adapter = types.SimpleNamespace(read=lambda path, expected=None, bind=bind: bind(Path(path), expected))
    audit = reader.resource_half_audit_path(actual, historical, adapter, bind)
    changed = ("command_argument", "dtype_audit", "to_command", "typed_command", "typed_fill")
    need(tuple(historical_proof["changed_R4_obligations"]) == changed,
         "all five original resource source obligations")
    obligations = {}
    for name in changed:
        old = historical_proof["obligations"][name]
        if name != "to_command":
            need(actual[name] == historical[name], "whole actual original resource wrapper: " + name)
        obligations[name] = dict(name=name, original_sha256=old["original_sha256"],
            actual_sha256=sha(actual[name]), actual_bytes=len(actual[name]),
            conditional_dtype_domain=[0, 1, 2, 3], canonical800_historical_obligation=old,
            canonical800_body_sha256=sha(historical[name]),
            relation="physical972 body and original-domain delegation; historical proof explicitly nested",
            historical_body_substituted_for_actual_body=False)
    return dict(schema="heptatorch.canonical972.actual-resource7-source-paths.v1",
        source_sha256=SOURCE, functions=972, actual_native_sha256=IMAGE,
        actual_build_sha256=BUILD, actual_units=21,
        actual_current_source_inverse=ctx.inverse,
        canonical800_source_paths=historical_proof,
        actual_original_command_route=route, actual_owner_offset_route=owner,
        actual_binary_original_domain_route=binary, actual_dtype_audit_original_domain=audit,
        changed_R4_obligations=list(changed), obligations=obligations,
        original_dtype_domain=[0, 1, 2, 3], original_resource_requests_must_exclude_unary_opcode=3,
        original_numeric_or_resource_assertions_modified=False,
        historical_bodies_substituted_for_actual_bodies=False,
        native_executed=False, Torch_executed=False, runtime_qualification_transferred=False)


def actual_fe_owner_paths(names, bind):
    ctx = context(bind)
    reader = load(RUNTIME / "canonical933_admission/fe_routes.py", bind,
                  FE_READER_SHA, "original_complete99_FE_body_reader")
    contract = json.loads(bind(RUNTIME / "half_addsub_fe_owner_contract.json", reader.OWNER_CONTRACT))
    tombstone = json.loads(bind(RUNTIME / "half_addsub_fe_tombstone_contract.json", reader.TOMBSTONE_CONTRACT))
    unit = contract["support_unit"]
    support = bind(ROOT / unit["path"], unit["sha256"])
    actual_support = bind(ctx.directory / "rng03.hepta", unit["sha256"])
    need(actual_support == support, "whole original rng03 source is actually compiled")
    result = reader.prove_bodies(ctx.source, ctx.canonical, actual_support, contract, tombstone, names)
    need(result["actual_functions"] == 972 and result["aggregate_functions"] == 97
         and result["linked_support_functions"] == 2,
         "all99 original allocation/retirement bodies are inspected without discarding any name")
    rows = [row for row in ctx.built["units"] if row["name"] == "rng03"]
    need(len(rows) == 1, "one actual linked rng03 object")
    linked = rows[0]
    obj = bind(ctx.directory / "rng03.o", ctx.profile["object_sha256"]["rng03"])
    need(linked["source_sha256"] == unit["sha256"]
         and linked["object_sha256"] == sha(obj) and linked["object_bytes"] == len(obj),
         "full original rounding source and its actual compiled/linked object")
    return dict(result, schema="heptatorch.canonical972.actual-FE-owner-paths.v1",
        actual_current_source_inverse=ctx.inverse,
        actual_source_sha256=SOURCE, canonical_source_sha256=CANONICAL,
        native_sha256=IMAGE, build_sha256=BUILD, actual_units=21,
        owner_contract_sha256=reader.OWNER_CONTRACT,
        tombstone_contract_sha256=reader.TOMBSTONE_CONTRACT,
        original_complete_body_reader_sha256=FE_READER_SHA,
        support_unit_binding=dict(name="rng03", historical_path=unit["path"],
            actual_source_path=str(ctx.directory / "rng03.hepta"), source_bytes=len(actual_support),
            source_sha256=sha(actual_support), object_bytes=len(obj), object_sha256=sha(obj),
            functions=18, complete17_object_build_and_link_admitted=False,
            complete21_object_build_and_link_admitted=True, actual_object_count=21,
            prior17_object_count_applies_only_to_historical933_build=True),
        scope="original Half/BF16 plus F32 FE packets and full allocation/retirement path in actual972",
        original_numeric_FE_owner_and_tombstone_predicates_must_execute=True,
        native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False)


def checked_transition(build, bodies, published_pins, constructor_names,
                       repository, directory, inputs, original_checked_transition):
    repository, directory = Path(repository).resolve(), Path(directory).resolve()
    ctx = context(inputs.bind, directory)
    helper = load(RUNTIME / "canonical933_constructor_admission/project.py", inputs.bind,
                  CONSTRUCTOR_READER_SHA, "historical933_constructor_semantic_reader")
    data = helper.contract(inputs.bind)
    actual = helper.parse_functions(ctx.source, 972)
    historical = helper.parse_functions(ctx.canonical, 800)
    need(build == ctx.built and bodies == actual,
         "every caller-supplied build field and full function body is the actual972 physical entity")
    # This older helper is used only for its unchanged27-body and original800
    # inverse obligations; its original933 build predicate is never substituted.
    helper.lineage(ctx.inverse["historical933_to800_inverse"], ctx.canonical)
    profile_raw = inputs.bind(repository / data["profile"]["relative"], helper.PROFILE_SHA)
    need(len(profile_raw) == data["profile"]["bytes"], "entire original constructor profile")
    profile = json.loads(profile_raw)
    selected = helper.semantic_domain(actual, historical, published_pins, constructor_names, profile, data)
    transition_path = repository / data["transition"]["relative"]
    transition_raw = inputs.bind(transition_path, helper.TRANSITION_SHA)
    need(len(transition_raw) == data["transition"]["bytes"], "complete unchanged original constructor transition")
    original = helper.load(transition_path, transition_raw, "actual972_original800_constructor_transition")
    need(original.OWNER800 == (CANONICAL, helper.HISTORICAL_IMAGE)
         and original.HELPERS == data["expected_helpers"]
         and set(original.EDITS) == set(data["required_reverse_edits"]),
         "original owner800 transition and all three original constructor inverses")
    need(original_checked_transition.__code__ == original.checked_transition.__code__
         and original_checked_transition.__globals__["EDITS"] == original.EDITS
         and original_checked_transition.__globals__["HELPERS"] == original.HELPERS
         and original_checked_transition.__globals__["OWNER800"] == original.OWNER800,
         "caller still supplies the unchanged original transition implementation")
    pins, old_proof = original.checked_transition(
        dict(source_sha256=CANONICAL, native_sha256=helper.HISTORICAL_IMAGE),
        historical, profile["function_pins"], tuple(constructor_names))
    need(old_proof is not None and old_proof["constructor_reverse_edits"] == data["required_reverse_edits"]
         and old_proof["observed_helper_pins"] == data["expected_helpers"]
         and old_proof["previously_qualified_runtime_result_transferred"] is False
         and pins == {name: sha(actual[name]) for name in constructor_names},
         "complete historical inverses independently match every actual972 constructor pin")
    proof = dict(old_proof)
    proof.update(schema="heptatorch.current972-original35-constructor-source-proof.v1",
        actual_build_sha256=BUILD, actual_source_sha256=SOURCE, actual_native_sha256=IMAGE,
        actual_functions=972, actual_units=21, actual_build_directory=str(directory),
        observation_repository=str(repository), native_source_repository=str(ROOT),
        historical_subject="recovered canonical800 source only; historical image not executed",
        historical_source_sha256=CANONICAL, historical_image_sha256=helper.HISTORICAL_IMAGE,
        historical933_constructor_contract_sha256=helper.CONTRACT_SHA256,
        complete_actual_source_inverse=ctx.inverse,
        unchanged_actual_and_recovered_body_sha256=selected,
        selected_whole_bodies=27, original_transition_helper_sha256=helper.TRANSITION_SHA,
        original_profile_sha256=helper.PROFILE_SHA,
        physical_observation_still_required=data["physical_domain"],
        original_observe_frozen_domain_unchanged=True, source_admission_only=True,
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return pins, proof


def preflight(output):
    raw = (HERE / "runtime.py").read_bytes()
    need(sha(raw) == RUNTIME_SHA, "frozen actual972 physical reader")
    rt = types.ModuleType("actual972_route_preflight_runtime")
    rt.__file__ = str(HERE / "runtime.py")
    exec(compile(raw, rt.__file__, "exec", dont_inherit=True, optimize=0), rt.__dict__)
    inputs = rt.Inputs()
    report = dict(schema="heptatorch.canonical972.original-domain-source-preflight.v1",
        status="FAIL", native_executed=False, Torch_executed=False, compiler_executed=False,
        numerical_qualification_transferred=False, original_all35_numerically_qualified=False)
    try:
        inputs.bind(Path(__file__).resolve())
        commands = {group: original_command_route(inputs.bind, group) for group in ("asstrided16", "resource7")}
        resources = resource_original_domain(inputs.bind)
        fe_reader = load(RUNTIME / "canonical933_admission/fe_routes.py", inputs.bind,
                         FE_READER_SHA, "preflight_original_FE_reader")
        owner = json.loads(inputs.bind(RUNTIME / "half_addsub_fe_owner_contract.json", fe_reader.OWNER_CONTRACT))
        tomb = json.loads(inputs.bind(RUNTIME / "half_addsub_fe_tombstone_contract.json", fe_reader.TOMBSTONE_CONTRACT))
        names = fe_reader.selected_names(owner, tomb)
        fe = actual_fe_owner_paths(names, inputs.bind)
        ctor = load(RUNTIME / "canonical933_constructor_admission/project.py", inputs.bind,
                    CONSTRUCTOR_READER_SHA, "preflight_original_constructor_reader")
        data = ctor.contract(inputs.bind)
        ctx = context(inputs.bind)
        profile = json.loads(inputs.bind(ROOT / data["profile"]["relative"], ctor.PROFILE_SHA))
        binding_path = ROOT / "tests/current_runtime_original35/binding.py"
        binding_raw = inputs.bind(binding_path, "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a")
        need("binding" not in sys.modules, "isolated preflight loads the complete original binding helper")
        ctor.load(binding_path, binding_raw, "binding")
        original = ctor.load(ROOT / data["transition"]["relative"],
            inputs.bind(ROOT / data["transition"]["relative"], ctor.TRANSITION_SHA),
            "preflight_original_constructor_transition")
        bodies = ctor.parse_functions(ctx.source, 972)
        pins, constructors = checked_transition(ctx.built, bodies, profile["function_pins"],
            tuple(data["constructor_names"]), ROOT, ctx.directory, inputs, original.checked_transition)
        # Negative controls target source-proof rejection, never numerical
        # expectations or the immutable native files on disk.
        rejected = []
        def reject(name, callback):
            try:
                callback()
            except (ValueError, AssertionError):
                rejected.append(name)
            else:
                raise ValueError("negative control accepted: " + name)
        reader, derivation = command_reader(inputs.bind)
        command_before = b'call(v467,v469,v470,v474,v475) {"function":"native_parameterized_threshold_unary"}'
        command_after = b'call(v467,v469,v470,v475,v474) {"function":"native_parameterized_threshold_unary"}'
        need(ctx.source.count(command_before) == 1, "one actual command argument-order control")
        reject("actual-command-unary-arguments-reordered", lambda: reader.prove_routes(
            ctx.source.replace(command_before, command_after, 1), ctx.canonical, "resource7"))
        reject("undeclared-original-command-domain", lambda: reader.prove_routes(ctx.source, ctx.canonical, "unary3"))
        support = inputs.bind(ctx.directory / "rng03.hepta", owner["support_unit"]["sha256"])
        reject("FE-selected-name-discarded", lambda: fe_reader.prove_bodies(
            ctx.source, ctx.canonical, support, owner, tomb, names[:-1]))
        reject("FE-unknown-name-added", lambda: fe_reader.prove_bodies(
            ctx.source, ctx.canonical, support, owner, tomb, names + ["unadmitted_external_leaf"]))
        reject("FE-actual-support-bytes-changed", lambda: fe_reader.prove_bodies(
            ctx.source, ctx.canonical, support + b"\n", owner, tomb, names))
        changed = dict(bodies)
        changed["tnew"] = changed["tnew"].replace(b"\n", b"\n ", 1)
        reject("constructor-actual-full-body-changed", lambda: ctor.semantic_domain(
            changed, ctor.parse_functions(ctx.canonical, 800), profile["function_pins"],
            tuple(data["constructor_names"]), profile, data))
        reject("constructor-original-name-discarded", lambda: ctor.semantic_domain(
            bodies, ctor.parse_functions(ctx.canonical, 800), profile["function_pins"],
            tuple(data["constructor_names"][:-1]), profile, data))
        need(inputs.recheck() and len(rejected) == 7, "all actual input entities remain exact")
        report.update(status="PASS_ACTUAL972_ORIGINAL_SOURCE_DOMAINS_ONLY",
            actual_source_sha256=SOURCE, actual_native_sha256=IMAGE, actual_build_sha256=BUILD,
            actual_functions=972, actual_units=21, commands=commands, resources=resources,
            FE_owner_paths=fe, constructors=constructors, constructor_pins=pins,
            source_negative_controls=rejected, all_inputs_unchanged=True)
    except BaseException:
        import traceback
        report["error"] = traceback.format_exc()
    report["inputs"] = inputs.records
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x") as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: report.get(key) for key in
        ("status", "actual_functions", "actual_units", "source_negative_controls", "error")}), flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = preflight(args.output)
    raise SystemExit(0 if report["status"] == "PASS_ACTUAL972_ORIGINAL_SOURCE_DOMAINS_ONLY" else 1)


if __name__ == "__main__":
    main()

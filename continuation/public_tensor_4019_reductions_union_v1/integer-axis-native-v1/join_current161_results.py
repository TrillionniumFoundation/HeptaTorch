#!/usr/bin/env python3
"""Re-read complete closed original reduction outputs; never execute a numerical suite."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

FIXED = json.loads(r'''{"parent_reduction_join":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/join_reduction_results.py","blob_sha":"261cee7f1f5fb5563b623cb7b5a3ff242b6509e4","bytes":37265,"sha256":"4523d1dfda7b464a2b58f86e15d6c06773324163b9508c5968f4f2811a8fca98"},"parent_unified_join":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/join_unified_results.py","blob_sha":"e4c555c1ca4951c5f7b548ebf8611209fb3883d4","bytes":23052,"sha256":"e4e68c6ff04e9762adbe50c7e0b813491c80d6770da7b03dbda499b35230e30d"},"regions":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/readback-regions.json","blob_sha":"e791e80729326d995a97467a0a3f3acf1009e71e","bytes":13782,"sha256":"0d265517bce0c6af755e7613b758eef59453e655b3d7b7f0c6770fcf07c542f9"},"public_source_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/fixture-input.json","blob_sha":"986ac83095f87df0871c50be78fab6fa40981f7a","bytes":216488,"sha256":"5389d7b008b2aec577a2025d0edacff501ec304f8d6a78f0c90ae1e88b31f3c6"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"},"public_parent_routes":["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis"],"integer161":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/run_current161.py","blob_sha":"ffd096d00a3fe183137d28a50a6e3b2d7ed06739","bytes":110814,"sha256":"b89e7608ea0e8e016722776a72fb33bde0515e1703e5ae570a38b058930b423a"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/fixture-input.json","blob_sha":"397002a2fda04d239708a772c8bb076623984316","bytes":193248,"sha256":"ba1e51e527871cb97c3688424b4b643c252b3996c5f26b1f16c09de69074edea"}},"base":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"supervisor":{"path":"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py","blob_sha":"68fdaa77e091c9357d97de5adb90718eeee4fd92","bytes":31530,"sha256":"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d"},"outer_inputs":{"integer161":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/collector-supervision-input.json","blob_sha":"d217df8ba29672419d4c81960ad83928c2950c82","bytes":2678,"sha256":"e0adcc5de8876dab91f6e6de2cec57c62dfec65cfedd0f972ad81b188f0d072b"}},"collectors":[{"key":"current4019_integer161","selector":"current4019_integer161","collection":"current161-source/integer161/qualification","supervision":"current161-source/integer161/collector-supervision","outer":"integer161","call_form":null}]}''')

def need(ok, message):
    if not ok:
        raise ValueError("public mean actual join: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


def fixed_source(root, pin):
    part = Path(pin["path"])
    need(not part.is_absolute() and ".." not in part.parts, "fixed relative SOURCE path")
    path = root / part
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete fixed source")
    raw = path.read_bytes()
    need(identity(raw) == {key:pin[key] for key in ("bytes", "sha256", "blob_sha")}
         and path.read_bytes() == raw, "whole fixed SOURCE identity: " + pin["path"])
    return raw


def load_context(root, family):
    pins = FIXED[family]
    body = fixed_source(root, pins["driver"])
    driver = types.ModuleType("combined_public_join_" + family)
    driver.__file__ = str(root / pins["driver"]["path"])
    exec(compile(body, driver.__file__, "exec", dont_inherit=True, optimize=0), driver.__dict__)
    fixed_source(root, pins["fixture"])
    F, fixture = driver.load_fixture(root, types.SimpleNamespace(fixture_sha256=pins["fixture"]["sha256"]))
    need(fixture == pins["fixture"] and F["programs"]["driver"] == pins["driver"],
         "one exact numerical driver and fixture, without caller overrides")
    base, adapter, env, helper = driver.boundary_environment(root, F, fixture,
                                                            "combined_join_" + family, False)
    canonical = driver.public_source_inputs(root, F)
    return dict(driver=driver, F=F, fixture=fixture, base=base, adapter=adapter,
                env=env, helper=helper, canonical=canonical)


def physical_json(context, path, fact=None):
    base, driver = context["base"], context["driver"]
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical actual report path")
    raw, actual = base.whole(path, None if fact is None else fact["identity"])
    need(fact is None or actual == fact, "complete original physical record remains unchanged")
    context["env"]["inputs"].bind(path, actual["identity"])
    return driver.decode(raw), actual, raw


def contained_fact(context, fact, directory):
    path = Path(fact["path"])
    path.relative_to(directory)
    need(path.resolve(strict=True) == path, "complete original member remains inside its physical scope")
    raw, actual = context["base"].whole(path, fact["identity"])
    need(actual == fact, "whole original member and physical identity")
    context["env"]["inputs"].bind(path, fact["identity"])
    return raw


def verify_package_and_build(context, out, report):
    base, driver, F = context["base"], context["driver"], context["F"]
    saved = report["complete_candidate_copy"]
    path = out / "candidate-copy-manifest.json"
    need(Path(saved["fact"]["path"]) == path, "same collector's original staged manifest")
    copied, fact, unused = physical_json(context, path, saved["fact"])
    need(copied == saved["value"]
         and copied["schema"] == "heptatorch.public4019-integer-axis.isolated-source-package.v1"
         and copied["status"] == "ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION"
         and "numerical_fixture" not in copied
         and copied["public_parent_routes_replayed"] == FIXED["public_parent_routes"]
         and copied["public_source_fixture"] == F["public_source_fixture"]
         and copied["common_build_fixture"] == F["common_build_fixture"]
         and copied["candidate"] == F["candidate"] and copied["component"] == F["component"]
         and copied["candidate_initializer"] == F["programs"]["initializer"]
         and copied["canonical_installation_modified"] is False
         and copied["candidate_installation_admitted"] is False
         and copied["actual_native"] is False,
         "complete original candidate manifest has both exact fixture roles and pending qualification")
    package = out / "candidate-package"
    need(Path(copied["candidate_package_root"]) == package,
         "separate original package for this collector")
    rows, added = copied["complete_files"], copied["added_files"]
    need(len(rows) == 26 and len({row["relative"] for row in rows}) == 26
         and {row["relative"] for row in rows if row["changed"]} ==
             {"heptatorch/tensors.py", "heptatorch/__init__.py"}
         and len(added) == 3, "original26 staged files, exact two changes and three admission files")
    for row in rows:
        relative = Path(row["relative"])
        need(not relative.is_absolute() and ".." not in relative.parts,
             "closed original package member path")
        before = row["complete_before"]
        old, again = base.whole(before["path"], before["identity"])
        need(again == before and driver.identity(old) == row["original_identity"],
             "complete original package source remains unchanged")
        context["env"]["inputs"].bind(before["path"], before["identity"])
        current = contained_fact(context, row["complete_after"], package)
        need(Path(row["complete_after"]["path"]) == package / relative
             and driver.identity(current) == row["candidate_identity"]
             and (old != current) == row["changed"],
             "every whole staged file and exact changed-body declaration")
    contract = F["profile_contract"]
    expected = {
        "heptatorch/" + contract["qualifier_filename"]: F["programs"]["qualifier"],
        "heptatorch/" + contract["verifier_filename"]: F["programs"]["package_verifier"],
        "heptatorch/" + contract["filename"]: None,
    }
    need({row["relative"]:row["source_pin"] for row in added} == expected,
         "only the canonical qualifier, verifier and current profile were added")
    profile = copied["candidate_profile"]
    for row in added:
        raw = contained_fact(context, row["complete_after"], package)
        need(Path(row["complete_after"]["path"]) == package / row["relative"],
             "exact staged admission file path")
        if row["source_pin"] is None:
            need(driver.decode(raw) == profile, "whole physical runtime profile equals manifest")
        else:
            need(raw == fixed_source(context["env"]["producer"], row["source_pin"]),
                 "whole installed admission program equals fixed SOURCE")
    construction = driver.decode(fixed_source(context["env"]["producer"], F["source_construction"]))
    need(profile["schema"] == contract["schema"] and profile["status"] == contract["status"]
         and profile["fixture"] == F["public_source_fixture"]
         and profile["source"] == contract["strict_native_union_source"] == construction["candidate_source"]
         and profile["old_image_qualification_transferred"] is False
         and F["common_build_fixture"] == F["build_fixture"],
         "canonical PUBLIC SOURCE, strict4019 source and common numerical build")
    build = Path(profile["build"])
    need(build.is_absolute() and build.resolve(strict=True) == build and build.is_dir(),
         "canonical common actual build directory")
    raw, build_fact = base.whole(build / "build/result.json", profile["complete_build_report"])
    built = driver.decode(raw)
    context["env"]["inputs"].bind(build / "build/result.json", build_fact["identity"])
    need(built["schema"] == "heptatorch.f64-mean-avx2-order-union.actual-build.v1"
         and built["status"] == "PASS_TYPED_PERMUTE_F64_MEAN_AD_UNION_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
         and built["fixture_input"] == {key:F["common_build_fixture"][key] for key in ("bytes", "sha256")}
         and built["candidate_source"] == profile["source"]
         and built["actual_cold_processes"] == 130 and len(built["cold"]) == 2
         and built["cold"][0]["image"] == built["cold"][1]["image"] == built["image"] == profile["native"]
         and built["error"] is None and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False,
         "same complete actual130-process two-cold build, with no numerical claim transferred")
    return dict(manifest=saved, profile=profile, build_report=build_fact, build=built)


def region_body(root, label, role, plan):
    entry = plan["collectors"][label]
    need(entry["driver"] == FIXED[label]["driver"] and entry["fixture"] == FIXED[label]["fixture"],
         "complete fixed numerical source endpoints for original readback")
    full = fixed_source(root, entry["driver"])
    row = entry["regions"][role]
    offset, size, indent = row["offset"], row["bytes"], row["indent"]
    raw = row["complete_source"].encode("utf-8")
    need(type(offset) is int and offset >= 0 and type(indent) is int
         and indent == (16 if role == "closed_child_readback" else 8)
         and len(raw) == size and identity(raw) == {key:row[key] for key in ("blob_sha", "bytes", "sha256")}
         and full[offset:offset+size] == raw and full.count(raw) == 1,
         "one entire unchanged original validation region at its exact full-file offset")
    lines = raw.splitlines(keepends=True)
    margin = b" " * indent
    need(all(line.startswith(margin) or not line.strip() for line in lines),
         "only the original enclosing indentation may be removed")
    body = b"".join(line[indent:] if line.startswith(margin) else line for line in lines)
    need(identity(body) == row["deindented_identity"], "complete lossless region indentation derivation")
    parsed = ast.parse(body, filename=entry["driver"]["path"] + ":" + role)
    forbidden = {"execute", "Popen", "run_suite", "Runtime", "Tensor", "native", "reference"}
    for node in ast.walk(parsed):
        need(not isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)),
             "closed-output readback has no added executable definitions or imports")
        if isinstance(node, ast.Call):
            name = node.func.attr if isinstance(node.func, ast.Attribute) else (
                node.func.id if isinstance(node.func, ast.Name) else None)
            need(name not in forbidden, "original region does not launch a process or execute tensor operations")
    return compile(body, entry["driver"]["path"] + ":" + role, "exec", dont_inherit=True, optimize=0)


def load_regions(root):
    plan = json.loads(fixed_source(root, FIXED["regions"]))
    need(plan["schema"] == "heptatorch.public4019-integer-axis.current161.original-closed-readback-regions.v1"
         and set(plan["collectors"]) == {"integer161"}
         and plan["regions_are_entire_original_post_process_validation_blocks"] is True
         and plan["only_whole_indent_removed_for_compilation"] is True
         and all(plan[key] is False for key in ("original_collector_reexecuted", "original_suite_reexecuted",
                 "original_command_or_Runtime_constructor_executed", "actual_native", "actual_Torch")),
         "complete source-owned pure stored-output verification plan")
    codes = {(label, role): region_body(root, label, role, plan)
             for label in ("integer161",) for role in ("closed_child_readback", "complete_comparator")}
    return plan, codes


def verify_source(context, output, report, label):
    driver, F = context["driver"], context["F"]
    source = report["complete_source_preflight"]
    path = output.parent / "source-preflight/source-report.json"
    need(source["fact"]["path"] == str(path), "same original sibling source preflight")
    value, fact, unused = physical_json(context, path, source["fact"])
    expected_status = "PASS_COMPLETE_SUM_AND_MULTI_AXIS_MEAN_INTEGER_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
    need(value == source["value"] and value["status"] == expected_status
         and value["fixture"] == context["fixture"] and value["actual_CPython"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["actual_supervised_smoke_processes"] == 1 and value["controlled_process_fixtures"] == 32
         and value["compiled"] == [pin for pin in F["files"] if pin["path"].endswith(".py")]
         and value["original_method_SOURCE_parent"] == F["original_frontend"]
         and value["original_method_controls_scope"] == "UNCHANGED_ORIGINAL_PARENT_METHOD_SOURCE_ONLY",
         "whole actual current collector preflight and separately scoped original method controls")
    required = {"dim_sum_SOURCE_controls":23, "mean_SOURCE_controls":49,
                "multi_axis_mean_SOURCE_controls":40, "serialization_SOURCE_controls":17}
    need(all(value[name] == count for name, count in required.items()), "complete original method control populations")
    admitted = driver.require_public_source_report(context["base"], context["env"],
        context["env"]["producer"], F,
        types.SimpleNamespace(public_source_report=output.parent.parent / "public-source/controls/source-controls-report.json"),
        output)
    need(admitted == value["complete_composed_public_SOURCE"],
         "whole fresh canonical package report remains exactly the one admitted before numerical execution")
    need(value["complete_versioned_control_source"] == driver.verify_versioned_population(context["env"]["producer"], F)
         and value["historical_322_comparisons_transferred"] is False,
         "the complete one-control migration was checked without transferring historical numerical results")
    context["adapter"].recorded_inputs(context["env"], value["complete_original_inputs_after"])
    return dict(complete_source=fact, complete_canonical_public_SOURCE=admitted["fact"])


def execute_original_readback(context, code, environment):
    driver = context["driver"]
    namespace = dict(driver.__dict__)
    namespace.update(environment)
    exec(code, namespace, namespace)
    return namespace


def verify_reduction_collection(context, root, scope, label, replay_output, codes):
    base, driver, F, adapter, env, helper = (context[key] for key in
                                            ("base", "driver", "F", "adapter", "env", "helper"))
    output = scope / label / "qualification"
    report, fact, unused = physical_json(context, output / "collection-report.json")
    expected_status = "PASS_CURRENT4019_INTEGER161X2_WITH_VERSIONED_GLOBAL_F64_NATIVE_AND_FIXED_TORCH"
    need(report["status"] == expected_status and report["fixture"] == context["fixture"]
         and report["candidate"] == F["candidate"] and report["component"] == F["component"]
         and report["complete_driver_identity"] == {key:F["programs"]["driver"][key] for key in ("blob_sha","bytes","sha256")}
         and report["actual_CPython"] is True and report["actual_Torch_in_collector"] is False
         and report["primary_present"] is False and report["complete_retention_errors"] == []
         and report["complete_package_before_and_after_rechecked"] is True
         and report["actual_Torch_reference_processes"] == 1 and report["actual_native_Runtime_processes"] == 2
         and report["original_supervisor"] == F["original_roles"]["process"]
         and report["per_child_timeout_seconds"] == 600
         and all(report[key] is False for key in ("Tensor_methods_simulated", "canonical_installation_modified",
                                                "candidate_installation_admitted", "full_PyTorch_qualification")),
         "whole complete original finite collector and actual closed process population")
    source = verify_source(context, output, report, label)
    package = verify_package_and_build(context, output, report)
    copied, copy_fact = package["manifest"]["value"], package["manifest"]["fact"]
    need(F["public_source_fixture"] == FIXED["public_source_fixture"]
         and F["build_fixture"] == FIXED["build_fixture"]
         and copied["candidate_profile"]["build"] == str(scope.parent / "native"),
         "the complete current161 collector uses the single common two-cold build")
    plan = driver.decode(env["inputs"].read(root / F["plan"]["path"], F["plan"]))
    extras = dict(sum_plan=driver.load_retained_sum_plan(base, env, root, F, plan))
    processes = report["complete_processes"]
    need(len(processes) == 3 and [row["name"] for row in processes] == ["torch","native-a","native-b"],
         "one original fixed reference and both native cold children")
    verified, children = [], []
    for original, backend, side in zip(processes, ("torch","native","native"), (None,"a","b"), strict=True):
        name = "torch" if side is None else "native-" + side
        need(original["name"] == name and original["backend"] == backend and original["side"] == side
             and original["status"] == "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK",
             "complete original child classification")
        directory, child_out = output / "processes" / name, output / "children" / name
        receipt = original["complete_original_supervisor"]
        argv = original["argv"]
        flags = ["-I","-B"] if backend == "torch" else ["-I","-S","-B"]
        expected = [argv[0], *flags, str(root / F["programs"]["driver"]["path"]), "child",
                    "--repository", str(root), "--fixture-sha256", context["fixture"]["sha256"],
                    "--backend", backend, "--output", str(child_out)]
        if side is not None:
            need(argv[0] == str(Path(sys.executable).resolve(strict=True)), "current exact native child interpreter")
            expected += ["--side", side, "--candidate-manifest", copy_fact["path"],
                         "--candidate-sha256", copy_fact["identity"]["sha256"]]
        need(argv == expected, "exact original finite child command without added options")
        streams = driver.verify_process(base, adapter, env, directory, receipt, argv, root)
        need(streams == original["complete_streams"], "complete original process streams reread unchanged")
        child, child_fact, unused = physical_json(context, child_out / "child-report.json",
                                                 original["complete_child_report"]["fact"])
        need(child == original["complete_child_report"]["value"], "whole actual child equals original retained return")
        row = copy.deepcopy(original)
        namespace = execute_original_readback(context, codes[(label,"closed_child_readback")], dict(
            base=base, adapter=adapter, env=env, helper=helper, root=root, I=F, pin=context["fixture"],
            report=copy.deepcopy(report), out=replay_output, plan=plan, row=row, directory=directory,
            child_out=child_out, backend=backend, side=side, argv=argv, receipt=receipt,
            copied=copied, copy_fact=copy_fact, **extras))
        need(row["status"] == "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK",
             "entire original post-process validation returned successfully")
        if backend == "torch":
            prior, again = original["complete_reference_readback"], row["complete_reference_readback"]
            need(prior["value"] == again["value"], "all original private boundary predicates and wheel entities match")
            saved, saved_fact, unused = physical_json(context, Path(prior["fact"]["path"]), prior["fact"])
            need(saved == prior["value"], "complete original retained private reference readback")
        else:
            admission = child["complete_candidate_admission"]
            readback = child["complete_original_native_readback"]
            terminal, unused, unused_raw = physical_json(context, Path(readback["runtime_report"]["path"]),
                                                         readback["runtime_report"])
            need(terminal["complete_original_build_readback"] == admission
                 and admission["schema"] == "heptatorch.public4019-integer-axis.complete-candidate-native-admission.v1"
                 and admission["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
                 and admission["fixture"] == FIXED["public_source_fixture"]
                 and admission["build_fixture"] == FIXED["build_fixture"]
                 and admission["complete_cold_audits"] == package["build"]["cold"]
                 and admission["complete_gate_report"] == package["build_report"]["identity"]
                 and admission["public_parent_routes_replayed"] == FIXED["public_parent_routes"]
                 and admission["cold_side"] == side
                 and admission["native"] == package["profile"]["native"]
                 and admission["source"] == {key:package["profile"]["source"][key] for key in ("bytes","sha256")},
                 "actual completed Runtime admission and complete same two-cold build remain exactly bound")
            prior, again = original["complete_independent_original_journal"], row["complete_independent_original_journal"]
            need({key:val for key,val in prior.items() if key != "fact"} ==
                 {key:val for key,val in again.items() if key != "fact"},
                 "all complete independently reread final journal identities and counts match")
            prior_value, unused, unused_raw = physical_json(context, Path(prior["fact"]["path"]), prior["fact"])
            again_value, unused, unused_raw = physical_json(context, Path(again["fact"]["path"]), again["fact"])
            need(prior_value == again_value, "entire original final journal readback matches independently")
        verified.append(dict(name=name, backend=backend, side=side, child=child_fact,
                             original_process=receipt, complete_streams=streams))
        children.append(child)
    comparisons_report = dict(complete_comparisons=[])
    execute_original_readback(context, codes[(label,"complete_comparator")], dict(
        base=base, reference=children[0], a=children[1], b=children[2], report=comparisons_report))
    comparisons = comparisons_report["complete_comparisons"]
    need(base.encode(comparisons) == base.encode(report["complete_comparisons"]),
         "the entire original encoded comparator reproduces every saved comparison")
    controls = sum(len(child["complete_suite_report"]["value"]["native_only_controls"]) for child in children[1:])
    owners = sum(len(child["complete_original_native_readback"]["complete_empty_Owner_checks"]) for child in children[1:])
    need(controls == report["native_only_controls_passed"] == 18
         and owners == report["complete_original_empty_Owner_proofs"] == 22
         and len(comparisons) == 322,
         "actual original finite controls and associated Owner proofs are recounted from whole children")
    current_controls = [row for child in children[1:]
                        for row in child["complete_suite_report"]["value"]["native_only_controls"]]
    supported = [row for row in current_controls if row["name"] == "mean-f64-global-supported-axis-refused"]
    need(len(supported) == report["versioned_global_F64_native_controls_passed"] == 2
         and all(row["status"] == "PASS" for row in supported)
         and report["eight_unchanged_native_controls_per_cold"] == 8
         and report["versioned_control_migration"] == plan["versioned_control_migration"]
         and report["old_global_F64_refusal_control_claimed_passed"] is False
         and report["historical_322_comparisons_transferred"] is False,
         "one explicit actual globalF64 migration per cold; no historical refusal or322 result transferred")
    adapter.recorded_inputs(env, report["complete_original_inputs_after"])
    need(base.whole(output / "collection-report.json", fact["identity"])[1] == fact,
         "entire complete original collection stayed unchanged during independent readback")
    return dict(family=label, collection=fact, source=source, candidate_manifest=copy_fact,
                profile=package["profile"], common_build_report=package["build_report"],
                complete_children=verified, comparisons=len(comparisons), native_controls=controls,
                empty_Owner_proofs=owners, versioned_global_F64_controls=len(supported),
                complete_control_migration=plan["versioned_control_migration"],
                original_comparator_reexecuted_readonly=True, historical_322_comparisons_transferred=False,
                native_Runtime_processes=2, fixed_reference_processes=1)


def verify_outer(root, scope, descriptor, plan, wrapper, base):
    directory = scope / descriptor["supervision"]
    collection = scope / descriptor["collection"]
    raw, fact = wrapper.whole_small(directory / "outer-receipt.json")
    report = json.loads(raw)
    selected = next(row for row in plan["collectors"] if row["key"] == descriptor["selector"])
    context = report["fixed_context"]
    need(report["status"] == "PASS_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION"
         and report["exit_code"] == 0 and report["timed_out"] is False
         and report["complete_cleanup_errors"] == []
         and report["fixed_limits"] == plan["limits"]
         and context["selected_collector"] == selected
         and context["original_collector_output"] == str(collection)
         and context["original_child_timeouts_seconds"] == [600,600,600]
         and context["no_original_case_or_guard_changes"] is True,
         "the entire selected original collector and descendants completed within original bounds")
    for key in ("complete_input","complete_wrapper"):
        source_fact = context[key]
        raw, again = wrapper.whole_small(source_fact["path"], source_fact["identity"])
        need(again == source_fact, "complete physical original supervisor source unchanged")
    need(context["complete_input"]["path"] == str(root / FIXED["outer_inputs"][descriptor["outer"]]["path"])
         and context["complete_wrapper"]["path"] == str(root / FIXED["supervisor"]["path"]),
         "original supervisor used the exact fixed input and wrapper")
    argv = context["original_argv"]
    need(report["argv"] == argv and argv[1:4] == ["-I","-S","-B"]
         and argv[5] == "collect" and (root / argv[4]).resolve(strict=True) == root / selected["driver"]["path"]
         and wrapper.option(argv, "--fixture-sha256") == selected["fixture"]["sha256"]
         and Path(wrapper.option(argv, "--repository")).resolve(strict=True) == root
         and Path(wrapper.option(argv, "--output")).resolve(strict=True) == collection
         and Path(wrapper.option(argv, "--build")).resolve(strict=True) == scope / "native",
         "exact original collect mode, complete fixture and one physical build")
    if descriptor["call_form"] is None:
        need("--call-form" not in argv, "this original collector has no public mean call-form option")
    else:
        need(wrapper.option(argv, "--call-form") == descriptor["call_form"],
             "both original real public mean call forms are retained separately")
    sealed = report["complete_stream_sealing"]
    need(sealed["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS",
         "all original collector raw streams were sealed after process termination")
    saved = sealed["complete_manifest"]
    raw, observed_fact = wrapper.whole_small(directory / "complete-stream-seal.json", saved["fact"]["identity"])
    need(observed_fact == saved["fact"], "entire original physical seal remains identical")
    observed = json.loads(raw)
    need(observed == saved["value"] and set(observed["complete_streams"]) == {"stdout","stderr"},
         "whole original seal and both complete output streams")
    streams = {}
    for name, prior in observed["complete_streams"].items():
        path = directory / ("collector." + name)
        need(prior["path"] == str(path), "exact original complete raw stream")
        streams[name] = wrapper.stream_fact(path, prior["physical"])
        need(streams[name] == prior, "all raw collector bytes reread to EOF after termination")
    return dict(key=descriptor["key"], complete_outer=fact, complete_seal=observed_fact,
                complete_streams=streams, original_output=str(collection),
                exact_original_collector=selected, public_call_form=descriptor["call_form"])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source","join"))
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--scope", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "isolated actual CPython3.12")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and output.resolve() == output and not output.exists() and not output.is_symlink(),
         "exact repository and fresh independent complete receipt")
    output.parent.mkdir(parents=True, exist_ok=True)
    report = dict(schema="heptatorch.public4019-integer-axis.current161.complete-readback.v1",
                  status="ENTERED", mode=args.mode, fixed_inputs=FIXED,
                  complete_join_source=identity(Path(__file__).read_bytes()),
                  actual_CPython=True, actual_native_in_join=False, actual_Torch_in_join=False,
                  actual_HIA_compiler=False, original_collector_reexecuted=False, original_suite_reexecuted=False,
                  live_process_or_memory_access=False, numerical_tolerance_used=False,
                  source_predictions_used_as_oracle=False, full_PyTorch_qualification=False,
                  historical_322_comparisons_transferred=False,
                  source_only_qualification_transferred=False, complete_retention_errors=[],
                  collections=[], primary_present=False)
    contexts, primary = {}, None
    try:
        for key in ("parent_reduction_join","parent_unified_join","build_fixture","public_source_fixture","base"):
            fixed_source(root, FIXED[key])
        plan, codes = load_regions(root)
        contexts["integer161"] = load_context(root, "integer161")
        context = contexts["integer161"]
        need(context["F"]["public_source_fixture"] == FIXED["public_source_fixture"]
             and context["F"]["build_fixture"] == FIXED["build_fixture"],
             "one entire current numerical context retains both exact public and build fixtures")
        wrapper_body = fixed_source(root, FIXED["supervisor"])
        wrapper = types.ModuleType("current161_original_bounded_outer")
        wrapper.__file__ = str(root / FIXED["supervisor"]["path"])
        exec(compile(wrapper_body, wrapper.__file__, "exec", dont_inherit=True, optimize=0), wrapper.__dict__)
        outer = json.loads(fixed_source(root, FIXED["outer_inputs"]["integer161"]))
        need(outer["wrapper"] == FIXED["supervisor"]
             and outer["limits"] == dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60)
             and len(outer["collectors"]) == 1
             and outer["collectors"][0]["driver"] == FIXED["integer161"]["driver"]
             and outer["collectors"][0]["fixture"] == FIXED["integer161"]["fixture"],
             "one exact frozen collector under the whole original bounded supervisor")
        if args.mode == "source":
            controls = []
            for role, field in (("closed_child_readback","offset"),("complete_comparator","complete_source")):
                changed = copy.deepcopy(plan)
                row = changed["collectors"]["integer161"]["regions"][role]
                row[field] = row[field] + 1 if field == "offset" else row[field][:-1]
                try:
                    region_body(root, "integer161", role, changed)
                except ValueError as error:
                    controls.append(dict(name="integer161-"+field, status="REJECTED", complete_error=error_record(error)))
                else:
                    raise ValueError("altered full original readback region was admitted")
            need(len(controls) == 2 and len(codes) == 2 and "torch" not in sys.modules,
                 "two original full regions compiled and both exact endpoint mutations refused")
            report.update(status="PASS_ACTUAL_CURRENT161_CPYTHON_CLOSED_READBACK_SOURCE_ONLY",
                          original_full_regions_compiled=2, actual_original_driver_contexts_loaded=1,
                          complete_rejection_controls=controls, region_statements_executed=False,
                          actual_numeric_execution_qualified=False)
        else:
            need(args.scope is not None, "explicit same-execution native collector scope")
            scope = args.scope.absolute()
            need(scope.resolve(strict=True) == scope and scope.is_dir(),
                 "whole current collector and common build outputs")
            output.relative_to(scope)
            closed_outer = verify_outer(root, scope, FIXED["collectors"][0], outer, wrapper, context["base"])
            replay = output.parent / "independent-original-readback"
            replay.mkdir(exist_ok=False)
            collection = verify_reduction_collection(context, root, scope / "current161-source",
                                                     "integer161", replay, codes)
            report["collections"].append(collection)
            totals = {name:collection[name] for name in ("comparisons","native_controls","empty_Owner_proofs",
                      "versioned_global_F64_controls","native_Runtime_processes","fixed_reference_processes")}
            need(totals == dict(comparisons=322,native_controls=18,empty_Owner_proofs=22,
                               versioned_global_F64_controls=2,native_Runtime_processes=2,fixed_reference_processes=1),
                 "finite totals derive from complete comparisons and independently associated original Owner evidence")
            report.update(status="PASS_ACTUAL_CURRENT4019_INTEGER161X2_WITH_EXPLICIT_GLOBAL_F64_MIGRATION_ONLY",
                          complete_totals=totals, common_profile=collection["profile"],
                          common_build_report=collection["common_build_report"],
                          complete_bounded_outer=closed_outer,
                          original_full_regions_compiled=2, region_statements_executed=True,
                          actual_numeric_execution_qualified=True, independent_finite_scope_only=True,
                          old_global_F64_refusal_control_claimed_passed=False)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_CURRENT161_READBACK"
        report["complete_primary"] = error_record(error)
    finally:
        for label, context in contexts.items():
            try:
                report.setdefault("complete_original_inputs_after", {})[label] = context["env"]["inputs"].finish()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(family=label, complete_error=error_record(error)))
                if primary is None:
                    primary = error
        report["primary_present"] = primary is not None
        if primary is not None or report["complete_retention_errors"]:
            report["status"] = "FAIL_COMPLETE_CURRENT161_READBACK"
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")
        need(len(raw) <= 16*(1<<20), "whole readback report fits the original16MiB record bound")
        with output.open("xb") as stream:
            need(stream.write(raw) == len(raw), "complete readback receipt")
        need(output.read_bytes() == raw, "entire retained readback receipt")
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], mode=args.mode, actual_CPython=True,
                          actual_native_in_join=False, actual_Torch_in_join=False,
                          full_PyTorch_qualification=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

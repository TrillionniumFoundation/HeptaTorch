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

FIXED = json.loads("{\"parent_public_join\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_f64_public_results.py\",\"blob_sha\":\"2faa16e26242d97823db2f3209df4993f7c2713e\",\"bytes\":67518,\"sha256\":\"9023164f355a3c2eb45f247b0667531e776da11b06079d2399f2781f6d08de66\"},\"regions\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/reduction-readback-regions.json\",\"blob_sha\":\"ad6988a5644b9607ea4952e9ec0f4da1216bfef9\",\"bytes\":28581,\"sha256\":\"a8c035f0ff2431287b781a6b15a637d990fa537921ad07aa08b89702bea5f72d\"},\"public_source_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"8f6f73ceb7aa80bf76de396e1f35ac6a74562cb2\",\"bytes\":291020,\"sha256\":\"592053090881ff773d823deb2ff39197302994d75484d392e7744618673986ea\"},\"build_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"99868bbebe8d719393cb3005fe2cf2d394ac6a12\",\"bytes\":202040,\"sha256\":\"e9d1e0d9e7b9e8467639246e8835db9f0f55143976de0ef0395f338730da7207\"},\"public_parent_routes\":[\"public11\",\"public_mean\",\"native_union\",\"public4019\",\"f32_mean100\",\"arg164\",\"reductions_union\",\"scalar_index\",\"export_closed_native_union\",\"composition_v2\",\"integer_axis\",\"integer_canonical\",\"scalar_owner_canonical\",\"f64_metadata_owner_canonical\"],\"f32\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_f32_mean100.py\",\"blob_sha\":\"2a2603254ce18a1b9fdda561fa4dad7928275d05\",\"bytes\":80350,\"sha256\":\"8da48f71dcc7b26d0150c2104ac2d80a3bbc5328ede11ae87e466de81d4998d1\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/f32-mean-fixture-input.json\",\"blob_sha\":\"b2a9517cef023884aad1a1b9e571b86fce0e5814\",\"bytes\":251511,\"sha256\":\"261ed674ad9883c26c545b088bd2754b246d262f856b293a0859c3cc924a110a\"}},\"arg\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_arg164_scalar29.py\",\"blob_sha\":\"1159ec377895cfb5426041a8de2a7a2ab1398c3a\",\"bytes\":87610,\"sha256\":\"ca4ab2abfb77e9ea316f040b36d9a231eb9bd01484661667fd520cc4a78786d0\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/arg-fixture-input.json\",\"blob_sha\":\"f1a52172dc48e393a9f3d46f92bc5815f933d388\",\"bytes\":254073,\"sha256\":\"bb95047dbf23ad2ff031ef332d76327b12321ad295a095c8c80008b231c4c97b\"}},\"terminal_provenance\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"}}")

def verify_owner_successor_provenance(base, terminal, proof, profile):
    expected = {"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta","blob_sha":"00ea4f1eae4724c56de25c64774f6ed63fc43bb0","bytes":49592,"sha256":"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"737e48f1449c8499f2ccc926f09e4f25c0234c32","bytes":62485,"sha256":"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"746b217187595d54a2db4aa83a940e3bdd0d7f5b","bytes":153001,"sha256":"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8"}}
    profiles = {"public4019-float32-metadata-owner-candidate-v1":"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1","float32-metadata-owner-original-core-suites-v1":"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"}
    base.need(type(profile) is str and profile in profiles,
              "one explicitly fixed current Owner successor profile")
    base.need(type(terminal) is dict and type(proof) is dict,
              "complete terminal and independently admitted build proof")
    base.need(terminal.get("owner_successor_profile") == profile
              and proof.get("schema") == profiles[profile]
              and proof.get("status") == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
              and terminal.get("original_Owner_source_unchanged") is False
              and proof.get("original_Owner_source_unchanged") is False
              and proof.get("exact_owner_successor_verified") is True
              and proof.get("all63_predecessor_non_owner_units_unchanged") is True
              and terminal.get("complete_original_build_readback") == proof,
              "exact current profile and full terminal/build Owner provenance join")
    for field, terminal_field in (("owner_source", "owner_successor_source"),
                                  ("owner_component", "owner_successor_component"),
                                  ("complete_unit_inputs", "owner_successor_complete_units")):
        base.need(proof.get(field) == terminal.get(terminal_field) == expected[field],
                  "full path/blob/bytes/SHA Owner successor provenance " + field)
    return True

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
         and copied["schema"] == "heptatorch.public4019-reductions-union.isolated-source-package.v1"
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
    need(built["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-build.v1"
         and built["status"] == "PASS_FLOAT32_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"] == F["owner_component"]
         and built["source_qualification"]["complete_unit_inputs"] == F["complete_unit_inputs"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True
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
    need(plan["schema"] == "heptatorch.public4019-reductions-scalar-composition.original-closed-readback-regions.v1"
         and set(plan["collectors"]) == {"f32", "arg"}
         and plan["regions_are_entire_original_post_process_validation_blocks"] is True
         and plan["only_whole_indent_removed_for_compilation"] is True
         and all(plan[key] is False for key in ("original_collector_reexecuted", "original_suite_reexecuted",
                 "original_command_or_Runtime_constructor_executed", "actual_native", "actual_Torch")),
         "complete source-owned pure stored-output verification plan")
    codes = {(label, role): region_body(root, label, role, plan)
             for label in ("f32", "arg") for role in ("closed_child_readback", "complete_comparator")}
    return plan, codes


def verify_source(context, output, report, label):
    driver, F = context["driver"], context["F"]
    source = report["complete_source_preflight"]
    path = output.parent / "source-preflight/source-report.json"
    need(source["fact"]["path"] == str(path), "same original sibling source preflight")
    value, fact, unused = physical_json(context, path, source["fact"])
    expected_status = ("PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY" if label == "f32"
                       else "PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY")
    need(value == source["value"] and value["status"] == expected_status
         and value["fixture"] == context["fixture"] and value["actual_CPython"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["actual_supervised_smoke_processes"] == 1 and value["controlled_process_fixtures"] == 32
         and value["compiled"] == [pin for pin in F["files"] if pin["path"].endswith(".py")]
         and value["original_method_SOURCE_parent"] == F["original_frontend"]
         and value["original_method_controls_scope"] == "UNCHANGED_ORIGINAL_PARENT_METHOD_SOURCE_ONLY",
         "whole actual current collector preflight and separately scoped original method controls")
    required = ({"dim_sum_SOURCE_controls":23, "mean_SOURCE_controls":49}
                if label == "f32" else {"arg_reduce_SOURCE_controls":46})
    need(all(value[name] == count for name, count in required.items()), "complete original method control populations")
    admitted = driver.require_public_source_report(context["base"], context["env"],
        context["env"]["producer"], F,
        types.SimpleNamespace(public_source_report=output.parent.parent / "public-source/controls/source-controls-report.json"),
        output)
    need(admitted == value["complete_composed_public_SOURCE"],
         "whole fresh canonical package report remains exactly the one admitted before numerical execution")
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
    expected_status = ("PASS_ACTUAL_PUBLIC4019_F32_MEAN100X2_AND_FOUR_LIFETIME_CONTROLS_PER_COLD"
                       if label == "f32" else
                       "PASS_ACTUAL_PUBLIC4019_ARG164X2_SCALAR29X2_AND_ALL_ORIGINAL_LIFETIME_CONTROLS")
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
         "both complete reductions use the common unified two-cold build")
    plan = driver.decode(env["inputs"].read(root / F["plan"]["path"], F["plan"]))
    extras = {}
    if label == "f32":
        extras["sum_plan"] = driver.load_retained_sum_plan(base, env, root, F, plan)
    else:
        scalar_module = driver.module(root, F["programs"]["scalar_index_api"], "unified_join_scalar_API")
        scalar_binding = scalar_module.load_current(root, base, F["programs"]["scalar_index_api"])
        extras.update(scalar_module=scalar_module, scalar_binding=scalar_binding)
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
            verify_owner_successor_provenance(base, terminal, admission,
                "public4019-float32-metadata-owner-candidate-v1")
            need(terminal["complete_original_build_readback"] == admission
                 and admission["schema"] == "heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1"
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
        if label == "arg":
            need(row["complete_scalar_index_readback"] == original["complete_scalar_index_readback"],
                 "whole original29 suite, stage, progress and independent four-proof adapter readback")
            if backend == "native":
                need(base.encode(row["complete_float32_owner_regression_readback"]) ==
                     base.encode(original["complete_float32_owner_regression_readback"]),
                     "entire independently repeated separate21 actual stopped readback equals original parent")
            else:
                need("complete_float32_owner_regression_readback" not in row
                     and child["float32_owner_regressions_entered"] is False
                     and child["float32_owner_regressions_returned"] is False,
                     "the original reference child does not acquire native supplemental authority")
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
    need(controls == report["native_only_controls_passed"] == 8
         and owners == report["complete_original_empty_Owner_proofs"] == (12 if label == "f32" else 10),
         "actual original finite controls and associated Owner proofs are recounted from whole children")
    extra = None
    if label == "arg":
        saved_comparisons = report["complete_scalar_index_comparisons"]
        need(len(saved_comparisons) == 2 and [row["side"] for row in saved_comparisons] == ["a","b"],
             "both original separate scalar comparison files")
        scalar_reports = [row["complete_scalar_index_readback"]["suite"]["value"] for row in processes]
        for index, row in enumerate(saved_comparisons, 1):
            saved, saved_fact, unused = physical_json(context, Path(row["fact"]["path"]), row["fact"])
            reproduced = extras["scalar_binding"]["modules"]["scalar_suite"].compare_scalar_index_suites(
                scalar_reports[index], scalar_reports[0], base)
            need(base.encode(saved) == base.encode(row["value"]) == base.encode(reproduced)
                 and reproduced["status"] == "PASS"
                 and all(item["equal"] is True for item in reproduced["comparisons"]),
                 "the unchanged original29 comparator reproduces every saved encoded observation")
        extra_controls = sum(len(value["native_only_controls"]) for value in scalar_reports[1:])
        extra_owners = sum(len(row["complete_scalar_index_readback"]["complete_original_native_readback"]
                              ["complete_empty_Owner_checks"]) for row in processes[1:])
        extra_pairs = sum(len(row["value"]["comparisons"]) for row in saved_comparisons)
        need(extra_pairs == report["scalar_index_exact_comparisons"] == 58
             and extra_controls == report["scalar_index_native_controls_passed"] == 6
             and extra_owners == report["scalar_index_complete_empty_Owner_proofs"] == 8
             and report["same_admitted_Runtime_for_original164_and_additional29"] is True,
             "separate actual scalar comparison/control/Owner populations share the original two native Runtimes")
        extra = dict(comparisons=extra_pairs, native_controls=extra_controls,
                     empty_Owner_proofs=extra_owners,
                     complete_comparison_files=[row["fact"] for row in saved_comparisons],
                     same_original_Runtime=True, original164_replaced=False)
    else:
        need(report["original_seven_control_suite_reexecuted"] is False
             and report["versioned_control_migration"] == plan["versioned_control_migration"],
             "the three old unsupported-domain assertions are recorded as a migration, never as passing controls")
    additional = None
    if label == "arg":
        complete = [row["complete_float32_owner_regression_readback"] for row in processes[1:]]
        need([row["cold_side"] for row in complete] == ["a", "b"]
             and all(row["status"] == "PASS_COMPLETE_ADDITIONAL_21_AND_ORIGINAL_CLOSE_READBACK"
                     and row["complete_actual_cases"] == 21
                     and row["complete_original_checkpoints"] == 67
                     and row["complete_original_empty_Owner_checks"] == 4
                     and row["all_three_original_API_Runtime_records_equal"] is True
                     and row["original_164_and29_replaced"] is False
                     and row["original_counts_replaced"] is False
                     and row["native_qualification_granted"] is False
                     and row["full_PyTorch_qualification"] is False for row in complete)
             and report["float32_owner_additional_native_cases"] ==
                 sum(row["complete_actual_cases"] for row in complete) == 42
             and report["float32_owner_additional_empty_Owner_checks"] ==
                 sum(row["complete_original_empty_Owner_checks"] for row in complete) == 8,
             "both complete additional21/67/4 actual cold readbacks are distinct from original populations")
        additional = dict(complete_native_child_reports=[row["child"] for row in verified[1:]],
            complete_parent_readback_encoded_identities=[base.identity(base.encode(row)) for row in complete],
            actual_cases=42, original_checkpoints=134, original_empty_Owner_checks=8,
            all_three_original_API_Runtime_records_equal=True,
            entire_current_driver_stopped_validation_reexecuted=True,
            original_1320_180_74_replaced=False)
    adapter.recorded_inputs(env, report["complete_original_inputs_after"])
    need(base.whole(output / "collection-report.json", fact["identity"])[1] == fact,
         "entire complete original collection stayed unchanged during independent readback")
    return dict(family=label, collection=fact, source=source, candidate_manifest=copy_fact,
                profile=package["profile"], common_build_report=package["build_report"],
                complete_children=verified, comparisons=len(comparisons), native_controls=controls,
                empty_Owner_proofs=owners, scalar_index=extra, float32_owner_additional=additional,
                original_comparator_reexecuted_readonly=True,
                native_Runtime_processes=2, fixed_reference_processes=1)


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
    report = dict(schema="heptatorch.public4019-reductions-scalar-composition.reduction-readback.v1",
                  status="ENTERED", mode=args.mode, fixed_inputs=FIXED,
                  complete_join_source=identity(Path(__file__).read_bytes()),
                  actual_CPython=True, actual_native_in_join=False, actual_Torch_in_join=False,
                  actual_HIA_compiler=False, original_collector_reexecuted=False, original_suite_reexecuted=False,
                  live_process_or_memory_access=False, numerical_tolerance_used=False,
                  source_predictions_used_as_oracle=False, full_PyTorch_qualification=False,
                  source_only_qualification_transferred=False, complete_retention_errors=[],
                  collections=[], primary_present=False)
    contexts, primary = {}, None
    try:
        fixed_source(root, FIXED["parent_public_join"])
        fixed_source(root, FIXED["terminal_provenance"])
        fixed_source(root, FIXED["build_fixture"])
        fixed_source(root, FIXED["public_source_fixture"])
        plan, codes = load_regions(root)
        for label in ("f32","arg"):
            contexts[label] = load_context(root, label)
            need(contexts[label]["F"]["public_source_fixture"] == FIXED["public_source_fixture"]
                 and contexts[label]["F"]["build_fixture"] == FIXED["build_fixture"],
                 "both entire current numerical contexts retain the fixed public and build fixtures")
        need(contexts["f32"]["canonical"] == contexts["arg"]["canonical"],
             "one unchanged full canonical public package")
        if args.mode == "source":
            controls = []
            for label, role, field in (("f32","closed_child_readback","offset"),
                                       ("arg","complete_comparator","complete_source")):
                changed = copy.deepcopy(plan)
                row = changed["collectors"][label]["regions"][role]
                row[field] = row[field] + 1 if field == "offset" else row[field][:-1]
                try:
                    region_body(root, label, role, changed)
                except ValueError as error:
                    controls.append(dict(name=label+"-"+field, status="REJECTED", complete_error=error_record(error)))
                else:
                    raise ValueError("altered full original readback region was admitted")
            need(len(controls) == 2 and len(codes) == 4 and "torch" not in sys.modules,
                 "four original full regions compiled and both exact endpoint mutations refused")
            report.update(status="PASS_ACTUAL_CPYTHON_CLOSED_READBACK_SOURCE_ONLY",
                          original_full_regions_compiled=4, actual_original_driver_contexts_loaded=2,
                          complete_rejection_controls=controls, region_statements_executed=False,
                          actual_numeric_execution_qualified=False)
        else:
            need(args.scope is not None, "explicit same-execution reduction collector scope")
            scope = args.scope.absolute()
            need(scope.resolve(strict=True) == scope and scope.is_dir(),
                 "whole current reduction outputs")
            output.relative_to(scope)
            replay = output.parent / "independent-original-readback"
            replay.mkdir(exist_ok=False)
            for label in ("f32","arg"):
                destination = replay / label
                destination.mkdir()
                report["collections"].append(verify_reduction_collection(
                    contexts[label], root, scope, label, destination, codes))
            left, right = report["collections"]
            need(left["profile"] == right["profile"]
                 and left["common_build_report"] == right["common_build_report"]
                 and left["profile"]["fixture"] == FIXED["public_source_fixture"],
                 "both independent reduction collections share the exact same whole public profile and build")
            totals = dict(comparisons=sum(row["comparisons"] for row in report["collections"])
                                      + right["scalar_index"]["comparisons"],
                          native_controls=sum(row["native_controls"] for row in report["collections"])
                                          + right["scalar_index"]["native_controls"],
                          empty_Owner_proofs=sum(row["empty_Owner_proofs"] for row in report["collections"])
                                             + right["scalar_index"]["empty_Owner_proofs"],
                          native_Runtime_processes=sum(row["native_Runtime_processes"] for row in report["collections"]),
                          fixed_reference_processes=sum(row["fixed_reference_processes"] for row in report["collections"]))
            need(totals == dict(comparisons=586, native_controls=22, empty_Owner_proofs=30,
                               native_Runtime_processes=4, fixed_reference_processes=2),
                 "all finite totals derive from complete original comparisons and independently associated Owner evidence")
            report.update(status="PASS_ACTUAL_F32_MEAN100_ARG164_AND_SCALAR29_COMPLETE_SUITES_ONLY",
                          complete_totals=totals, common_profile=left["profile"],
                          complete_additional_Float32_Owner=right["float32_owner_additional"],
                          common_build_report=left["common_build_report"],
                          original_full_regions_compiled=4, region_statements_executed=True,
                          actual_numeric_execution_qualified=True, independent_finite_scope_only=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_REDUCTION_READBACK"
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
            report["status"] = "FAIL_COMPLETE_REDUCTION_READBACK"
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

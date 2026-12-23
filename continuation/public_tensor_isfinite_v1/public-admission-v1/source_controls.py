#!/usr/bin/env python3
"""Whole current Owner/isfinite source admission and actual package imports only.

All transport replies in the delegated45 method controls are explicit fixtures.
This program never constructs Runtime, Tensor or Owner and never imports Torch.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_isfinite_v1/public-admission-v1/"
FIXED_FRONTEND = json.loads(r'''{"component":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/frontend-component.json","blob_sha":"a6f73146105d5a8a4472114e87d39d1c30f5d35d","bytes":418325,"sha256":"73e1b7f03faf835b2ba74b8f4e6a1f37daf7b4952c0032ccd6c6a00e9a5a7063"},"runtime":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-tensors.py","blob_sha":"755b55cba2ff8c64ae0699ad0e8cf30c92dbecf2","bytes":153284,"sha256":"7b8367abd832e14502586382b8df330640200af79e28482554713db7798b10cc"},"initializer":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-init.py","blob_sha":"c6fc1de405597c8c26a998140bff3b793cdef3d5","bytes":484,"sha256":"f010647554e768bd9d2347593b8ce831d4c5886688535ec0e0ba7b0678b01e2d"},"source_input":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/source-input.json","blob_sha":"a6a3744041ce674bb4a3f2754a7cb0f5197f0778","bytes":27838,"sha256":"5e607474ec3210421ec93cb9fbb828419cace331913f0c9b74e9ab5935a64500"},"source_controls":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/source_controls.py","blob_sha":"1e6e55fcc7d3dc2c8212e32c84ed36b013bf13df","bytes":43726,"sha256":"0afc3073cf777d1eadb7c9f750d4ed0bddac5e28fe5d6b013ff516775a805a53"},"construction":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/source-construction.json","blob_sha":"1ca5ab9fdcd924fa743ae619d5b54e327db675ed","bytes":150102,"sha256":"c1972376db599a7c46f4409776f2d36a2a4a4c471455d33bf6ca0961a0b8403c"}}''')
FIXED_PARENT = json.loads(r'''{"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"},"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate-tensors.py","blob_sha":"d61df06c0e55bb88dccfaeac6895d6ece686657c","bytes":151023,"sha256":"656d4de387237c5819cf3afe8357ca696c05ce8fad4653d58d084c426b96aea0"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/runtime-loading-component.json","blob_sha":"b0a6e50dc6cbeade098cd3815a8296e526306b4c","bytes":187291,"sha256":"5390873f743ffbd590167de275fc20a740f26a5ca85506ef089c317935d9dc80"},"qualifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate_admission.py","blob_sha":"fc2fe05767085abb0f715cef3af826644d7df6ff","bytes":55716,"sha256":"77cd1555f5d1c5fd94c7d6c4eb906f34b72a5eb992f1e8509c46081429cd86bc"},"package_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/package_verifier.py","blob_sha":"31f06d7c4faf36f966fb3b1811895607fdb14050","bytes":89658,"sha256":"d042b0b0222cbf43abac5cdfa8e8e9661bb35e9877ac5a1b296189364324af00"},"source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/source_controls.py","blob_sha":"d41a2fcaf182076be1bc15493b6e7176b8992845","bytes":33512,"sha256":"de1d87930582ea5b101fbbf0dec2fb524ed2c4bc7fc6953a5a79280f80d60950"},"stage_package":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/stage_public_package.py","blob_sha":"b796ffef3a80b4c4cea2cbcb0c51c618df17fef4","bytes":33270,"sha256":"bae2adcaf4822e8e02724fcb7012e8ac2a21d3e73333af427a0db7b2821135aa"}}''')
REPORT_SCHEMA = "heptatorch.public-isfinite.admission-source-report.v1"
REPORT_STATUS = "PASS_ACTUAL_CPYTHON_ISFINITE_ADMISSION_SOURCE_ONLY"


def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and encode(decode(saved)) == raw and encode(value) == raw,
         "complete saved report bytes, decoded re-encoding and unchanged returned encoding")
    return fact


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


class Inputs:
    def __init__(self, root):
        self.root, self.rows, self.raw = root, {}, {}

    def read(self, pin):
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and ".." not in rel.parts and "." not in rel.parts,
             "exact source-owned relative input")
        path = self.root / rel
        raw, fact = whole(path, pin)
        key = str(path)
        if key in self.rows:
            need(self.rows[key] == dict(pin=pin, fact=fact) and self.raw[key] == raw,
                 "every repeated complete input pin and physical identity agree")
        else:
            self.rows[key] = dict(pin=pin, fact=fact)
            self.raw[key] = raw
        return raw

    def recheck(self):
        for key, row in self.rows.items():
            raw, fact = whole(Path(key), row["pin"])
            need(fact == row["fact"] and raw == self.raw[key], "all complete source inputs remain unchanged")
        return copy.deepcopy(self.rows)



def source_module(inputs, pin, name):
    raw = inputs.read(pin)
    module = types.ModuleType(name)
    module.__file__ = str(inputs.root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.read(pin) == raw, "complete imported SOURCE helper unchanged")
    return module



def rejection(report, name, action):
    need(name not in {row["name"] for row in report["negative_controls"]}, "unique rejection")
    try:
        action()
    except ValueError as error:
        row = dict(name=name, status="REJECTED", complete_error=error_record(error))
        report["negative_controls"].append(row)
        return row
    raise ValueError("invalid complete source accepted: " + name)


def negative_controls(V, I, inputs, output, report):
    changes = (
        ("old-fixture-schema", ("schema",), "heptatorch.scalar-index-owner-repair.public-surface-fixture.v1"),
        ("wrong-current-parent-fixture", ("current_parent_fixture",), FIXED_FRONTEND["source_input"]),
        ("wrong-complete-frontend-component", ("isfinite_frontend_component", "sha256"), "0" * 64),
        ("old-profile-cannot-fallback", ("profile_contract", "filename"), "profiles/training-runtime.json"),
        ("old-initializer-cannot-omit-export", ("programs", "initializer"), FIXED_PARENT["initializer"]),
        ("wrong-Owner-source", ("owner_source", "sha256"), "0" * 64),
        ("wrong-complete64-unit-manifest", ("complete_core_unit_inputs", "sha256"), "0" * 64),
        ("old-qualifier-cannot-admit-new-frontend", ("programs", "qualifier"), FIXED_PARENT["qualifier"]),
    )
    for name, path, replacement in changes:
        chosen = copy.deepcopy(I)
        target = chosen
        for key in path[:-1]:
            target = target[key]
        prior = copy.deepcopy(target[path[-1]])
        target[path[-1]] = copy.deepcopy(replacement)
        record = rejection(report, name, lambda chosen=chosen: V.verify(chosen, inputs.read))
        record["complete_mutation"] = dict(path=list(path), before=prior, after=replacement)

    def altered(name, pin, raw, bind):
        chosen = copy.deepcopy(I)
        changed_pin = dict(pin, **identity(raw))
        bind(chosen, changed_pin)
        saved = output / (name + ".controlled-source")
        with saved.open("xb") as stream:
            stream.write(raw)
        retained, fact = whole(saved, changed_pin)
        need(retained == raw, "complete actual controlled source file")
        def read(selected):
            if selected["path"] == changed_pin["path"]:
                need(selected == changed_pin, "one exact controlled input identity")
                return whole(saved, changed_pin)[0]
            return inputs.read(selected)
        row = rejection(report, name, lambda: V.verify(chosen, read))
        row["controlled_file"] = fact
        row["original_source_changed"] = False

    component_pin = I["runtime_loading_component"]
    C = decode(inputs.read(component_pin))
    C["full_parent_routes"] = False
    def bind_component(chosen, pin):
        chosen["component"] = chosen["runtime_loading_component"] = pin
    altered("complete-component-route-claim", component_pin, encode(C), bind_component)

    runtime_pin = I["programs"]["runtime_candidate"]
    runtime_raw = inputs.read(runtime_pin)
    original = b'record, = self._exchange_locked([(122, value._handle, 0, 0, 0, 0, 0, 0)])'
    need(runtime_raw.count(original) == 1, "exact one new isfinite operation")
    def bind_runtime(chosen, pin):
        chosen["candidate"] = chosen["programs"]["runtime_candidate"] = pin
    altered("wrong-real-isfinite-opcode", runtime_pin,
            runtime_raw.replace(original, original.replace(b"[(122,", b"[(123,")), bind_runtime)

    qualifier_pin = I["programs"]["qualifier"]
    qualifier_raw = inputs.read(qualifier_pin)
    original = b'and report["actual_cold_processes"] == 130'
    need(qualifier_raw.count(original) == 1, "exact retained complete native process count")
    def bind_qualifier(chosen, pin):
        chosen["programs"]["qualifier"] = pin
    altered("changed-full-native-admission-body", qualifier_pin,
            qualifier_raw.replace(original, original.replace(b"130", b"129")), bind_qualifier)

    allowed = V.CONFIG["annotation_allowlist"]
    need(len(allowed) == 7, "exact fixed seven original annotated unit endpoints")
    for row in allowed:
        decorated = dict(row["pin"], name=row["name"])
        normalized = V.normalized_pin(decorated)
        need(normalized == row["pin"] and inputs.read(normalized) == inputs.read(row["pin"]),
             "whole fixed parent endpoint accepts its exact fixed name only")
        report["annotated_pin_positive_controls"].append(
            dict(name=row["name"], source=row["pin"], status="PASS", complete_identity=identity(inputs.read(normalized))))
    wrong = dict(allowed[0]["pin"], name=allowed[0]["name"] + "-wrong")
    rejection(report, "changed-annotated-parent-name", lambda: V.normalized_pin(wrong))
    need(len(report["negative_controls"]) == 12
         and len(report["annotated_pin_positive_controls"]) == 7,
         "all twelve new actual refusals and seven whole original annotated endpoints")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.repository.absolute(), args.output.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated unoptimized CPython3.12 SOURCE")
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and args.fixture.absolute() == root / (PREFIX + "fixture-input.json"),
         "one exact canonical source checkout and fixture")
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(root),
         "fresh separate SOURCE output")
    output.mkdir(parents=True)
    report = dict(schema=REPORT_SCHEMA, status="ENTERED", actual_CPython=True, source_only=True,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        Runtime_constructed=False, Tensor_constructed=False, Owner_constructed=False,
        numerical_qualification_claimed=False, old_image_qualification_transferred=False,
        source_transport_replies_are_explicit_fixtures=True, full_PyTorch_qualification=False,
        exact_final_method_source_executed=False, manual_package_exports_assigned=False,
        compiled=[], negative_controls=[], annotated_pin_positive_controls=[], method_controls=[],
        packages=[], complete_retention_errors=[], primary_present=False)
    inputs, primary, fixture_fact = Inputs(root), None, None
    try:
        fixture_raw, fixture_fact = whole(args.fixture.absolute())
        need(fixture_fact["identity"]["sha256"] == args.fixture_sha256, "whole caller-bound canonical input")
        I = decode(fixture_raw)
        need(I["schema"] == "heptatorch.public-isfinite.public-surface-fixture.v1"
             and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
             and I["isfinite_frontend_component"] == FIXED_FRONTEND["component"]
             and I["isfinite_source_input"] == FIXED_FRONTEND["source_input"]
             and I["current_parent_fixture"] == FIXED_PARENT["fixture"],
             "separate current isfinite canonical admission input")
        names = set()
        for pin in I["files"]:
            need(set(pin) == {"path", "blob_sha", "bytes", "sha256"} and pin["path"] not in names,
                 "complete unique four-field source inventory")
            names.add(pin["path"])
            body = inputs.read(pin)
            if pin["path"].endswith(".py"):
                compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
                report["compiled"].append(pin)
        self_pin = I["programs"]["source_controls"]
        need(self_pin["path"] == PREFIX + "source_controls.py"
             and whole(Path(__file__).resolve(strict=True), self_pin)[0] == inputs.read(self_pin),
             "complete actual executing source program")
        report["fixture"] = dict(path=PREFIX + "fixture-input.json", **identity(fixture_raw))
        report["complete_inputs_before"] = inputs.recheck()
        verifier = source_module(inputs, I["programs"]["package_verifier"], "isfinite_exact_admission_verifier")
        component, original, candidate = verifier.verify(I, inputs.read)
        need(candidate == inputs.read(I["programs"]["runtime_candidate"])
             and component["full_parent_routes"] is True
             and component["prior_complete_twelve_parent_verifier_executed"] is True
             and component["current_HIA_units_changed"] is False
             and component["self_seed_candidate_composed"] is False,
             "whole predecessor verification and separate full isfinite frontend route")
        report["complete_runtime_component"] = I["runtime_loading_component"]
        report["whole_parent_routes"] = component["whole_parent_route_roles"]
        report["complete_native_admission_body"] = component["complete_native_admission_body"]
        stage = source_module(inputs, I["programs"]["stage_package"], "isfinite_actual_staging_source")
        pin, saved, admitted = stage.source_inputs(root, I)
        need(pin == report["fixture"] and saved == fixture_raw and admitted == I,
             "actual staging helper opens this exact canonical fixture")
        report["actual_staging_source_path_read"] = dict(source=pin, status="PASS")

        base = source_module(inputs, I["original_roles"]["physical_common"], "isfinite_original_file_custody")
        old_driver = source_module(inputs, I["programs"]["original_mean_driver"], "isfinite_original_package_importer")
        five_helper = source_module(inputs, I["programs"]["original_mean_source_controls"], "isfinite_original_five_import_controls")
        binder = source_module(inputs, I["programs"]["bind_public_package"], "isfinite_original_public_initializer")
        extension = source_module(inputs, I["programs"]["public_api_extension"], "isfinite_original_mean_call_forms")
        def verify_callback(selected_root, selected):
            need(selected_root == root, "same complete source checkout")
            return verifier.verify(selected, inputs.read)
        def execute_callback(selected_base, selected_root, selected, tensors, registered, selected_binder, binding):
            package = stage.execute_public_package(
                selected_base, selected_root, selected, tensors, registered, selected_binder, binding)
            need(package.isfinite is tensors.isfinite and "isfinite" in package.__all__
                 and "isfinite" in tensors.__all__ and callable(tensors.Tensor.isfinite)
                 and callable(tensors.Tensor.__index__) and callable(tensors.Tensor.argmin)
                 and callable(tensors.Tensor.argmax) and package.mean is tensors.mean,
                 "all real initializer exports preserve current mean/index/arg and add both isfinite forms")
            return package
        five = five_helper.run(base, root, I, output / "original-five",
            old_driver.import_candidate_modules, old_driver.remove_candidate_modules,
            binder, extension, verify_callback, execute_callback)
        need(five["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
             and len(five["controlled_cases"]) == 5
             and all(row["status"] == "PASS" for row in five["controlled_cases"]),
             "all five unchanged actual complete package import/rejection/cleanup controls")
        report["complete_original_five_controls"] = five

        frontend = source_module(inputs, FIXED_FRONTEND["source_controls"], "isfinite_original_exact_method_controls")
        original_input = decode(inputs.read(FIXED_FRONTEND["source_input"]))
        frontend_component, original_route = frontend.verify_component(original_input, inputs.read)
        report["complete_isolated_frontend_source_routes"] = original_route
        selected = copy.deepcopy(original_input)
        selected["programs"]["runtime_candidate"] = I["programs"]["runtime_candidate"]
        selected["programs"]["initializer"] = I["programs"]["initializer"]
        def record(name, action):
            need(name not in {row["name"] for row in report["method_controls"]}, "unique final-method source control")
            row = dict(name=name, status="RUNNING")
            report["method_controls"].append(row)
            try:
                row["details"] = action()
                row["status"] = "PASS"
            except BaseException as error:
                row.update(status="FAIL", complete_error=error_record(error))
        report["packages"].append(frontend.run_package(
            root, selected, inputs.read, output, candidate=False, record=record))
        report["packages"].append(frontend.run_package(
            root, selected, inputs.read, output, candidate=True, record=record))
        report["exact_final_method_source_executed"] = True
        need([row["name"] for row in report["method_controls"]] == original_input["method_source_control_names"]
             and len(report["method_controls"]) == original_input["method_source_control_count"] == 45
             and all(row["status"] == "PASS" for row in report["method_controls"]),
             "all45 unchanged method controls execute the final candidate AST with explicit transport fixtures")
        negative_controls(verifier, I, inputs, output, report)
        need("torch" not in sys.modules and not frontend.package_namespace(),
             "no Torch import and no candidate namespace survives actual source controls")
        report["complete_file_count"] = len(I["files"])
        report["complete_python_count"] = len(report["compiled"])
        report["actual_original_import_controls"] = 5
        report["additional_complete_package_imports"] = 2
        report["exact_final_method_control_count"] = 45
        report["new_admission_rejection_count"] = 12
        report["annotated_parent_pin_control_count"] = 7
        report["status"] = REPORT_STATUS
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ISFINITE_ADMISSION_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            report["complete_inputs_after"] = inputs.recheck()
            if fixture_fact is not None:
                need(whole(args.fixture.absolute(), fixture_fact["identity"])[1] == fixture_fact,
                     "complete canonical fixture is physically unchanged")
            report["all_complete_inputs_unchanged"] = True
        except BaseException as error:
            report["complete_retention_errors"].append(error_record(error))
            if primary is None:
                primary = error
            else:
                primary.add_note("complete source retention also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None or report["complete_retention_errors"]:
            report["status"] = "FAIL_ISFINITE_ADMISSION_SOURCE"
        try:
            write(output / "source-report.json", report)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete final source report also failed: " + repr(error))
            print(json.dumps(dict(final_report_error=error_record(error)), sort_keys=True), file=sys.stderr, flush=True)
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], actual_CPython=True, source_only=True,
        actual_native=False, actual_Torch=False, method_controls=45, original_import_controls=5,
        additional_complete_package_imports=2, new_rejections=12, annotated_parent_pins=7), sort_keys=True))


if __name__ == "__main__":
    main()

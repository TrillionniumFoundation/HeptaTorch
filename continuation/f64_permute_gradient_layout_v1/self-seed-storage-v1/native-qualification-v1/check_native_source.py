#!/usr/bin/env python3
"""SOURCE-only binding controls, then a separate closed immutable SOURCE admission.

No Tensor/Owner, HIA compiler, native executable, or Torch process is created.
The original numeric collectors and comparison functions are imported only to
exercise their complete input loaders. Production admission remains in the
separately pinned source_admission module.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/"
SCHEMA = "heptatorch.permute-self-seed-current4019.native-bindings-source.v1"
PASS = "PASS_CURRENT4019_SELF_SEED_NATIVE_BINDINGS_SOURCE_ONLY"
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
CONTROL_NAMES = (
    "whole-original-forward-inverse-and-numerical-bodies",
    "actual-native-and-reference-context-loaders",
    "complete-current4019-source-recipe",
    "held-admission-refuses-before-source-read",
    "real-file-whole-identity-mismatch",
    "wrong-outer-deadline-rejected",
    "wrong-pressure-plan-rejected",
    "wrong-reference-binding-rejected",
)

def need(value, message):
    if not value:
        raise ValueError("self-seed native SOURCE: " + message)

def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def decode(raw):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            need(key not in value, "unique JSON key")
            value[key] = item
        return value
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def relative(root, name):
    path = Path(name)
    need(type(name) is str and not path.is_absolute() and path.as_posix() == name
         and all(p not in ("", ".", "..") for p in path.parts), "closed source-owned path")
    value = root
    for part in path.parts:
        value /= part
        need(not value.is_symlink(), "no source symlink")
    return value

def whole(path, pin=None):
    path = path.absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical complete file")
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= 16 << 20, "bounded complete source regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read((16 << 20) + 1)
        need(stream.read(1) == b"", "complete source EOF")
        after = os.fstat(stream.fileno())
    final = path.stat()
    need(len(raw) == before.st_size and
         all(getattr(before,k) == getattr(opened,k) == getattr(after,k) == getattr(final,k) for k in FIELDS),
         "complete physical source remains stable")
    actual = identity(raw)
    if pin is not None:
        need(actual == {k:pin[k] for k in ("blob_sha", "bytes", "sha256")}, "whole fixed identity")
    return raw, dict(path=str(path), identity=actual, physical={k:getattr(final,k) for k in FIELDS})

class Inputs:
    def __init__(self, root, pins):
        self.root, self.registry, self.rows, self.bodies = root, {}, {}, {}
        for pin in pins:
            need(type(pin) is dict and set(pin) == PIN_FIELDS and type(pin["bytes"]) is int
                 and 0 <= pin["bytes"] <= 16 << 20, "one exact physical source pin")
            need(pin["path"] not in self.registry, "unique declared source path")
            self.registry[pin["path"]] = pin

    def read(self, pin):
        need(type(pin) is dict and set(pin) == PIN_FIELDS
             and self.registry.get(pin["path"]) == pin, "exact complete source registry binding")
        raw, fact = whole(relative(self.root,pin["path"]),pin)
        need(pin["path"] not in self.rows or self.rows[pin["path"]] == fact,
             "repeated source physical fact")
        self.rows[pin["path"]], self.bodies[pin["path"]] = fact, raw
        return raw

    def finish(self):
        need(set(self.rows) == set(self.registry), "every complete fixed source was read")
        previous = copy.deepcopy(self.rows)
        for pin in self.registry.values():
            self.read(pin)
        need(self.rows == previous, "all complete source inputs unchanged")
        return [dict(pin=self.registry[path],fact=self.rows[path]) for path in sorted(self.rows)]

def module(inputs, pin, name):
    raw = inputs.read(pin)
    value = types.ModuleType(name)
    value.__file__ = str(relative(inputs.root,pin["path"]))
    exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def error(value):
    return dict(type_module=type(value).__module__, type=type(value).__qualname__,
                message=str(value), representation=repr(value),
                traceback="".join(traceback.format_exception(value)))

def save(path, value):
    raw = encode(value)
    need(len(raw) <= 16 << 20, "complete derived SOURCE report budget")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete derived write")
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path)
    need(saved == raw, "whole derived report readback")
    return fact

def definition(raw, name):
    tree = ast.parse(raw, mode="exec")
    nodes = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))
             and n.name == name]
    need(len(nodes) == 1, "one complete original top-level definition " + name)
    node, lines = nodes[0], raw.splitlines(keepends=True)
    return b"".join(lines[node.lineno-1:node.end_lineno])

def literal_route(row, inputs):
    before, after = inputs.read(row["parent"]), inputs.read(row["candidate"])
    need(before == row["before"].encode("utf-8") and after == row["after"].encode("utf-8"),
         "whole physical forward/inverse endpoints")
    current = before
    for edit in row["literal_edits"]:
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(type(at) is int and at >= 0 and current[at:at+len(old)] == old, "exact forward literal")
        current = current[:at] + new + current[at+len(old):]
    need(current == after, "complete forward endpoint")
    for edit in reversed(row["literal_edits"]):
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(current[at:at+len(new)] == new, "exact inverse literal")
        current = current[:at] + old + current[at+len(new):]
    need(current == before, "complete original source restored")
    protected = []
    for item in row.get("unchanged_top_level_regions",[]):
        name = item["name"]
        left, right = definition(before,name), definition(after,name)
        need(left == right, "unchanged complete original definition " + name)
        protected.append(dict(name=name,complete_AST_definition=identity(left)))
    return dict(parent=row["parent"],candidate=row["candidate"],literal_edits=len(row["literal_edits"]),
                whole_forward=True,whole_inverse=True,complete_protected_definitions=protected)

def json_route(row, inputs):
    before, after = decode(inputs.read(row["parent"])), decode(inputs.read(row["candidate"]))
    need(before == row["before"] and after == row["after"], "complete JSON physical endpoints")
    def apply(value, reverse):
        value = copy.deepcopy(value)
        edits = reversed(row["json_edits"]) if reverse else row["json_edits"]
        for item in edits:
            path, op = item["path"], item["op"]
            need(type(path) is list and path and op in ("add","remove","replace"), "closed JSON route")
            target = value
            for key in path[:-1]:
                target = target[key]
            key = path[-1]
            add, remove = op == ("remove" if reverse else "add"), op == ("add" if reverse else "remove")
            if add:
                need(key not in target, "JSON addition is absent")
                target[key] = copy.deepcopy(item["before" if reverse else "after"])
            else:
                need(target[key] == item["after" if reverse else "before"], "exact complete JSON prior value")
                if remove:
                    del target[key]
                else:
                    target[key] = copy.deepcopy(item["before" if reverse else "after"])
        return value
    need(apply(before,False) == after and apply(after,True) == before, "whole JSON forward/inverse")
    if "files" in before:
        need(after["files"][:len(before["files"])] == before["files"], "all original source entries and order retained")
    return dict(parent=row["parent"],candidate=row["candidate"],json_edits=len(row["json_edits"]),
                whole_forward=True,whole_inverse=True)

def bindings(I, main, pressure, reference, outer):
    roles = I["roles"]
    need(main["programs"]["driver"] == roles["main_driver"]
         and main["source_construction"] == roles["construction"]
         and main["programs"]["source_admission"] == roles["admission"]
         and main["paired_cases"] == 27 and main["full_comparisons_planned"] == 54
         and main["per_child_timeout_seconds"] == 600
         and main["scope"]["candidate_core_functions"] == 4019
         and main["scope"]["candidate_scoped_functions"] == 4047
         and main["scope"]["main_calls"] == 45458 and main["scope"]["main_external_calls"] == 31868
         and main["scope"]["Owner_c7_included"] is False,
         "complete original Main54 algorithms bound to this separate current4019 image")
    need(pressure["roles"]["driver"] == roles["native_driver"]
         and pressure["roles"]["comparator"] == roles["comparator"]
         and pressure["roles"]["main_driver"] == roles["main_driver"]
         and pressure["roles"]["main_fixture"] == roles["main_fixture"]
         and pressure["roles"]["source_construction"] == roles["construction"]
         and pressure["roles"]["reference_driver"] == roles["reference_driver"]
         and pressure["roles"]["reference_input"] == roles["reference_input"]
         and pressure["roles"]["plan"] == roles["pressure_plan"]
         and pressure["roles"]["suite"] == roles["pressure_suite"]
         and pressure["case_count"] == 16 and pressure["native_processes"] == 2
         and pressure["reference_processes"] == 2 and pressure["per_child_timeout_seconds"] == 600
         and pressure["planned_actual_cross_backend_comparisons"] == 32
         and pressure["original_54_cases_and_comparator_modified"] is False,
         "all original16 pressure cases and complete32/16/16 populations")
    need(reference["program"] == roles["reference_driver"]
         and reference["roles"]["plan"] == roles["pressure_plan"]
         and reference["roles"]["suite"] == roles["pressure_suite"]
         and reference["constructor_contract"] == pressure["reference_constructor_contract"],
         "whole unchanged independent-leaf reference source and plan")
    profiles = [
        dict(key="main54",driver=roles["main_driver"],fixture=roles["main_fixture"],
             fixture_argument="--fixture-sha256",fixture_path_argument=None,child_timeouts_seconds=[600,600,600]),
        dict(key="native16",driver=roles["native_driver"],fixture=roles["native_input"],
             fixture_argument="--input-sha256",fixture_path_argument="--input",child_timeouts_seconds=[600,600]),
        dict(key="reference16",driver=roles["reference_driver"],fixture=roles["reference_input"],
             fixture_argument="--input-sha256",fixture_path_argument="--input",child_timeouts_seconds=[600,600])]
    need(outer["schema"] == "heptatorch.collector.outer-supervision.fixed-input.v1"
         and outer["wrapper"] == roles["outer_wrapper"]
         and outer["original_process"] == roles["original_process"]
         and outer["limits"] == dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60)
         and all(type(x) is int for x in outer["limits"].values())
         and outer["collectors"] == profiles
         and all(type(x) is int and x == 600 for row in outer["collectors"]
                 for x in row["child_timeouts_seconds"]),
         "exact original bounded supervisor, processes and complete3/2/2 child declarations")

def rejection(name, action):
    try:
        action()
    except ValueError as exc:
        return dict(name=name,status="REJECTED",complete_error=error(exc))
    raise ValueError("expected exact SOURCE rejection: " + name)

def source(I, inputs, output):
    roles, report = I["roles"], dict(complete_controls=[],complete_code_routes=[],complete_JSON_routes=[])
    main, pressure, reference, outer = [decode(inputs.read(roles[key])) for key in
                                        ("main_fixture","native_input","reference_input","outer_input")]
    for pin in I["code_derivations"]:
        proof = decode(inputs.read(pin))
        report["complete_code_routes"].extend(literal_route(row,inputs) for row in proof["routes"])
    proof = decode(inputs.read(I["input_derivation"]))
    report["complete_JSON_routes"] = [json_route(row,inputs) for row in proof["routes"]]
    bindings(I,main,pressure,reference,outer)
    report["complete_controls"].append(dict(name=CONTROL_NAMES[0],status="PASS_SOURCE_ONLY"))
    C = module(inputs,roles["comparator"],"self_seed_source_actual_comparator")
    ctx = C.load_contexts(argparse.Namespace(repository=inputs.root,
        input=inputs.root/roles["native_input"]["path"],input_sha256=roles["native_input"]["sha256"],
        main_fixture_sha256=roles["main_fixture"]["sha256"]))
    need(ctx["I"] == pressure and ctx["native_context"]["J"] == main
         and ctx["reference_context"]["I"] == reference and "torch" not in sys.modules,
         "actual original complete native/reference source loaders, without Torch")
    ctx["native_context"]["D"].verify_component(inputs.root,main)
    report["complete_context_source_rechecks"] = {
        label:ctx[label]["env"]["inputs"].recheck() for label in ("native_context","reference_context")}
    report["complete_original_field_contract"] = C.field_contract()
    report["complete_controls"].append(dict(name=CONTROL_NAMES[1],status="PASS_SOURCE_ONLY"))
    A = module(inputs,roles["admission"],"self_seed_source_closed_admission")
    report["complete_current_source_recipe"] = A.verify_recipe(main,inputs.read)
    report["complete_controls"].append(dict(name=CONTROL_NAMES[2],status="PASS_SOURCE_ONLY"))
    held = module(inputs,roles["held_admission"],"self_seed_source_original_HELD_admission")
    reads = []
    def forbidden(pin):
        reads.append(pin)
        raise AssertionError("no fixed read is permitted before missing immutable report refusal")
    report["complete_controls"].append(rejection(CONTROL_NAMES[3],lambda:held.admit(main,forbidden)))
    need(held.ADMITTED_SOURCE_REPORT is None and reads == [],
         "HELD production entry refuses before IO and cannot accept input JSON admission")
    raw = inputs.read(roles["comparator"])
    path = output/"real-file-identity-control.bin"
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw),"whole actual SOURCE fixture write")
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(path,roles["comparator"])[0] == raw,"positive full physical readback for original comparator bytes")
    wrong = dict(roles["comparator"],sha256="0"*64)
    report["complete_controls"].append(rejection(CONTROL_NAMES[4],lambda:whole(path,wrong)))
    bad = copy.deepcopy(outer)
    bad["limits"]["execution_seconds"] = 3601
    report["complete_controls"].append(rejection(CONTROL_NAMES[5],
        lambda:bindings(I,main,pressure,reference,bad)))
    bad = copy.deepcopy(pressure)
    bad["roles"]["plan"]["sha256"] = "0"*64
    report["complete_controls"].append(rejection(CONTROL_NAMES[6],
        lambda:bindings(I,main,bad,reference,outer)))
    bad = copy.deepcopy(reference)
    bad["program"]["sha256"] = "0"*64
    report["complete_controls"].append(rejection(CONTROL_NAMES[7],
        lambda:bindings(I,main,pressure,bad,outer)))
    need([row["name"] for row in report["complete_controls"]] == list(CONTROL_NAMES)
         and [row["status"] for row in report["complete_controls"]] ==
             ["PASS_SOURCE_ONLY"]*3+["REJECTED"]*5, "all eight closed real source controls")
    report.update(actual_complete_native_reference_context_loaders=True,
        actual_numeric_comparison_called=False,actual_Tensor_or_Owner_constructed=False,
        original_main54_comparisons_required=54,original_pressure_cross_comparisons_required=32,
        original_pressure_native_cold_comparisons_required=16,
        original_pressure_reference_cold_comparisons_required=16,
        source_controls=8,positive_source_controls=3,rejection_source_controls=5,
        held_original_source_report_admitted=None,native_activation_permitted=False)
    return report

def admit(I, inputs, fresh_source_path):
    roles = I["roles"]
    main = decode(inputs.read(roles["main_fixture"]))
    A = module(inputs,roles["admission"],"self_seed_actual_immutable_source_admission")
    # The complete immutable source-owned actual report is the first production gate.
    admitted = A.admit(main,inputs.read)
    need(fresh_source_path is not None,"fresh same-job full SOURCE report path")
    raw, fact = whole(fresh_source_path)
    current = A.validate_report(decode(raw),decode(inputs.read(A.FIXED["source_input"])))
    need(current["counts"]["aggregate_boundary_controls"] == 4
         and current["aggregate_boundary_controls"] == A.AGGREGATE_CONTROL_ROWS,
         "fresh same-job complete original-parser regression gate")
    return dict(complete_immutable_SOURCE_admission=admitted,
                fresh_same_job_SOURCE_report=dict(fact=fact,value=current),
                actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
                native_qualification_granted=False,old_image_qualification_transferred=False)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input-path",required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--mode",choices=("source","admit"),required=True)
    parser.add_argument("--fresh-source-report",type=Path)
    args = parser.parse_args()
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[4],
         "one exact current source repository")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize and "torch" not in sys.modules,
         "actual isolated unoptimized CPython3.12 without Torch")
    need(args.input_path == PREFIX+"native-source-input.json","one closed source input path")
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink() and root not in output.parents,
         "fresh SOURCE output outside repository")
    output.mkdir(parents=True,exist_ok=False)
    need(output.resolve(strict=True) == output,"physical SOURCE output")
    report = dict(schema=SCHEMA,status="ENTERED",source_only=True,mode=args.mode,
        actual_CPython=True,actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
        actual_numeric_comparison_called=False,native_activation_permitted=False,
        old4010_image_qualification_transferred=False,Owner_c7_included=False,
        primary_present=False,complete_retention_errors=[])
    inputs, primary, prior_modules = None, None, set(sys.modules)
    try:
        raw, input_fact = whole(relative(root,args.input_path))
        need(input_fact["identity"]["sha256"] == args.input_sha256,"whole fixed caller input")
        I = decode(raw)
        need(I["schema"] == "heptatorch.permute-self-seed-current4019.native-bindings-input.v1"
             and I["status"] == "BOUND_ACTUAL_SOURCE_PENDING_FRESH_NATIVE54_AND_PRESSURE16"
             and I["checker"]["path"] == PREFIX+"check_native_source.py",
             "closed actual SOURCE and original numeric binding declaration")
        inputs = Inputs(root,I["files"])
        need(root/I["checker"]["path"] == Path(__file__).resolve(strict=True),
             "this exact own-pinned SOURCE checker")
        compiled = []
        for pin in I["files"]:
            body = inputs.read(pin)
            if pin["path"].endswith(".py"):
                compile(body,pin["path"],"exec",dont_inherit=True,optimize=0)
                compiled.append(pin)
        need(I["expected"]["physical_files"] == len(I["files"])
             and I["expected"]["physical_bytes"] == sum(p["bytes"] for p in I["files"])
             and I["expected"]["Python_files"] == len(compiled),
             "all complete fixed SOURCE programs compiled before imports")
        report.update(input=dict(path=args.input_path,fact=input_fact),
                      complete_compiled_python=compiled)
        result = source(I,inputs,output) if args.mode == "source" else admit(I,inputs,args.fresh_source_report)
        report.update(result)
        need("torch" not in sys.modules,"no actual Torch import")
        report["complete_fixed_inputs"] = inputs.finish()
        again, after = whole(relative(root,args.input_path))
        need(again == raw and after == input_fact,"complete declared input unchanged")
        report["all_complete_source_inputs_unchanged"] = True
        report["status"] = PASS if args.mode == "source" else "PASS_IMMUTABLE_AND_FRESH_SELF_SEED_SOURCE_ADMISSION_ONLY"
    except BaseException as exc:
        primary = exc
        report["status"] = "FAIL_SELF_SEED_NATIVE_BINDING_SOURCE_ONLY"
        report["complete_primary"] = error(exc)
        traceback.print_exception(exc,file=sys.stderr)
    finally:
        if inputs is not None:
            try:
                report["complete_fixed_inputs_after"] = inputs.finish()
            except BaseException as exc:
                report["complete_retention_errors"].append(error(exc))
                if primary is None:
                    primary = exc
                report["status"] = "FAIL_SELF_SEED_NATIVE_BINDING_RETENTION"
        removed = []
        for name in sorted(set(sys.modules)-prior_modules,reverse=True):
            if name.startswith(("frontend_pressure16_semantic_native_","seed_alias_reference_")):
                del sys.modules[name]
                removed.append(name)
        report["complete_source_namespace_cleanup"] = dict(removed=removed,
            original_module_names_preserved=not bool(prior_modules-set(sys.modules)),
            Torch_absent="torch" not in sys.modules)
        report["primary_present"] = primary is not None
        try:
            fact = save(output/"source-report.json",report)
            print(json.dumps(dict(schema=SCHEMA,status=report["status"],complete_report=fact,
                source_only=True,actual_native=False,actual_Torch=False,
                native_qualification_granted=False),sort_keys=True,allow_nan=False),flush=True)
        except BaseException as exc:
            traceback.print_exception(exc,file=sys.stderr)
            if primary is None:
                primary = exc
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()

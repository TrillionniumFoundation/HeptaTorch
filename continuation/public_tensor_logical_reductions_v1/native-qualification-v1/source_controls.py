#!/usr/bin/env python3
"""Executable SOURCE-only logical collector contracts; no native/Torch execution.

Literal source recipes and raw binary inputs are read completely. Controlled
recorders test argument forwarding and protocol/retention interfaces only; they
are not Tensor implementations or numerical observations.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import traceback
import types

FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
SOURCE_LIMIT = 1024*1024
PIN_FIELDS = {"path","blob_sha","bytes","sha256"}
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/native-qualification-v1/source_controls.py"
SCHEMA = "heptatorch.public-logical.finite-collector-source-input.v1"
STATUS = "PASS_ACTUAL_CPYTHON_LOGICAL_COLLECTOR_SOURCE_ONLY"

def need(value, message):
    if not value:
        raise ValueError("predicate extension SOURCE: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON " + value)))


def whole(path, *, limit=SOURCE_LIMIT):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical complete file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "bounded ordinary complete file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "opened physical identity")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in FIELDS), "complete stable file read")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(final, key) for key in FIELDS})


def error_record(error):
    return dict(type_module=type(error).__module__, type=type(error).__name__,
                message=str(error), notes=list(getattr(error, "__notes__", [])),
                traceback="".join(traceback.format_exception(error)))


def replay(before, after, edits, count):
    need(type(edits) is list and len(edits) == count, "closed literal edit population")
    current = before
    for edit in edits:
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(type(at) is int and at >= 0 and old != new and current.count(old) == 1
             and current[at:at + len(old)] == old, "one complete forward literal")
        current = current[:at] + new + current[at + len(old):]
    need(current == after, "complete forward endpoint")
    for edit in reversed(edits):
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(current.count(new) == 1 and current[at:at + len(new)] == new, "one complete inverse literal")
        current = current[:at] + old + current[at + len(new):]
    need(current == before, "complete inverse restores every parent byte")


def definitions(raw):
    lines, result, current_class, counts = raw.decode("utf-8").split("\n"), [], None, {}
    for index, line in enumerate(lines):
        if re.match(r"^class ", line):
            current_class = re.match(r"^class (\w+)", line).group(1)
        elif re.match(r"^\S", line) and not line.startswith("@") and not line.startswith("class "):
            current_class = None
        top = re.match(r"^def (\w+)\(", line)
        method = re.match(r"^    def (\w+)\(", line) if current_class else None
        if not top and not method:
            continue
        indent = "    " if method else ""
        name = (current_class + "." if method else "") + (method or top).group(1)
        start = index
        while start > 0 and lines[start - 1].startswith(indent + "@"):
            start -= 1
        end = index + 1
        while end < len(lines) and not re.match("^" + indent + r"(?:def |class |@)", lines[end]):
            if indent and re.match(r"^[^\s#]", lines[end]) and lines[end].strip():
                break
            end += 1
        occurrence = counts.get(name, 0)
        counts[name] = occurrence + 1
        body = ("\n".join(lines[start:end]) + ("\n" if end < len(lines) else "")).encode("utf-8")
        result.append(dict(name=name, occurrence=occurrence, source=body))
    return result



def source_module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result


def reject(action, *, message=None, kinds=(ValueError,)):
    try:
        action()
    except kinds as error:
        need(message is None or message in str(error), "specific intended SOURCE refusal")
        return dict(rejected=True,complete_error=error_record(error))
    raise ValueError("expected SOURCE rejection did not occur")


def verify_routes(read, proof):
    results = []
    for row in proof["routes"]:
        before,after = read(row["before"]),read(row["after"])
        replay(before,after,row["edits"],len(row["edits"]))
        actual_before,actual_after = definitions(before),definitions(after)
        for kept in row["protected_complete_definitions"]:
            body = kept["complete_body"].encode()
            need(identity(body) == wanted(kept) and before.count(body) == after.count(body) == 1,
                 "entire original protected source region")
            need(any(item["name"] == kept["name"] and item["occurrence"] == kept["occurrence"]
                     and item["source"] == body for item in actual_before)
                 and any(item["name"] == kept["name"] and item["occurrence"] == kept["occurrence"]
                         and item["source"] == body for item in actual_after),
                 "whole original function boundary, not a substring")
        results.append(dict(role=row["role"],before=row["before"],after=row["after"],
                            literal_edits=len(row["edits"]),
                            protected_complete_regions=len(row["protected_complete_definitions"])))
    original = proof["original_complete_comparator"]
    need(read(original["pin"]).count(original["complete_body"].encode()) == 1
         and identity(original["complete_body"].encode()) == wanted(original)
         and proof["original_comparison_sources_modified"] is False
         and proof["no_tolerance_or_host_truth_oracle"] is True,
         "entire original comparator remains immutable ancestry")
    mapping = proof["original_complete_error_mapping"]
    need(read(mapping["pin"]).count(mapping["complete_body"].encode()) == 1
         and identity(mapping["complete_body"].encode()) == wanted(mapping),
         "entire original exact error classifier")
    return results


def verify_fixture_route(read, proof, key, fixture_pin, retained):
    need(proof["schema"] == "heptatorch.public-logical.held-numeric-fixture-routes.v1"
         and proof["actual_native"] is False and proof["actual_Torch"] is False,
         "explicit complete held fixture derivation")
    route = proof["routes"][key]
    need(route["after"] == fixture_pin and route["original_ordered_file_prefix_retained"] is True,
         "one exact held family input route")
    before,after = read(proof["before"]),read(fixture_pin)
    current = decode(before)
    need(list(current) == proof["before_key_order"] and current["files"] == retained,
         "whole actual original fixture and ordered original inputs")
    for change in proof["common_changes"]+route["changes"]:
        field = change["field"]
        present = field in current
        need(present is change["before_present"]
             and (not present or current[field] == change["before"]), "exact original fixture field")
        if change["after_present"]:
            current[field] = copy.deepcopy(change["after"])
        else:
            del current[field]
    need(current["files"] == retained, "no mutation of original ordered files")
    current["files"] += copy.deepcopy(proof["appended_files"])
    need(set(current) == set(proof["after_key_order"]), "exact final held fixture fields")
    current = {field:current[field] for field in proof["after_key_order"]}
    def encoded(value):
        return (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
    need(encoded(current) == after, "whole exact held fixture forward endpoint")
    need(current["files"][:len(retained)] == retained
         and current["files"][len(retained):] == proof["appended_files"], "strict original prefix plus named append")
    current["files"] = copy.deepcopy(retained)
    for change in reversed(proof["common_changes"]+route["changes"]):
        field = change["field"]
        present = field in current
        need(present is change["after_present"]
             and (not present or current[field] == change["after"]), "exact inverse held fixture field")
        if change["before_present"]:
            current[field] = copy.deepcopy(change["before"])
        else:
            del current[field]
    need(set(current) == set(proof["before_key_order"]), "exact restored original fields")
    current = {field:current[field] for field in proof["before_key_order"]}
    need(encoded(current) == before, "whole original numeric fixture inverse")
    return dict(before=proof["before"],after=fixture_pin,whole_forward_inverse=True,
                retained_ordered_inputs=len(retained),appended_inputs=len(proof["appended_files"]))


def source_forwarding(suite, originals, form):
    calls = []
    marker = object()
    operation = originals["operation"]
    class SourceOperand:
        def any(self, *, dim=None, keepdim=False):
            calls.append(("any","tensor",self,dim,keepdim))
            return marker
        def all(self, *, dim=None, keepdim=False):
            calls.append(("all","tensor",self,dim,keepdim))
            return marker
    def function(name):
        def forwarded(value, *, dim=None, keepdim=False):
            calls.append((name,"functional",value,dim,keepdim))
            return marker
        return forwarded
    package = types.SimpleNamespace(any=function("any"),all=function("all"))
    cls = suite.native_api_class(types.SimpleNamespace(NativeAPI=object),originals)
    api = object.__new__(cls)
    api.package = package
    operand = SourceOperand()
    records = []
    for index,spec in originals["selected"]:
        expected_dim,expected_keepdim = originals["contract"].call_arguments(spec)
        result = api.predicate(operand,form,spec)
        actual = calls[-1]
        need(result is marker and actual[:2] == (operation,form) and actual[2] is operand
             and type(actual[3]) is type(expected_dim) and actual[3] == expected_dim
             and type(actual[4]) is type(expected_keepdim) and actual[4] == expected_keepdim,
             "actual complete public forwarding method preserves literal type/value/order")
        records.append(dict(recipe_key=spec["recipe_key"],call_form=form,
                            dim_type=type(actual[3]).__name__,dim_value=actual[3],
                            keepdim_type=type(actual[4]).__name__,keepdim=actual[4]))
    need(len(calls) == len(records) == 18, "all separately labeled parser fixtures forwarded")
    return dict(actual_complete_method_called=True,controlled_recorders_only=True,
                Tensor_constructed=False,Runtime_constructed=False,native_execution=False,records=records)


def readback_file_controls(base, suite, directory):
    directory.mkdir()
    rows = []
    def payload(name, raw):
        root = directory/name
        root.mkdir()
        item = suite.write_blob(base,root,raw,{})
        return root,item
    raw = b"\x00\x80\x7f\xff\x01\x00"
    root,item = payload("positive",raw)
    value = suite.read_observation(base,root,{"logical":item,"storage":item,"label":"controlled bytes"})
    need(value == {"logical":raw,"storage":raw,"label":"controlled bytes"},
         "unchanged original reader returned every physical byte")
    rows.append(("whole-original-byte-reader",dict(bytes=len(raw),actual_file_IO=True)))
    root,item = payload("changed",raw)
    (root/item["path"]).write_bytes(raw[:-1]+b"\x01")
    rows.append(("byte-reader-rejects-mutated-body",reject(lambda:suite.read_observation(base,root,{"logical":item}))))
    root,item = payload("escaped",raw)
    bad=dict(item,path="../"+Path(item["path"]).name)
    rows.append(("byte-reader-rejects-noncanonical-CAS",reject(lambda:suite.read_observation(base,root,{"logical":bad}))))
    root,item = payload("symlink",raw)
    path=root/item["path"]
    target=root/"actual.bin"
    path.rename(target)
    path.symlink_to(target)
    rows.append(("byte-reader-rejects-symlink",reject(lambda:suite.read_observation(base,root,{"logical":item}))))
    root,item = payload("oversize",raw)
    bad=dict(item,bytes=(1<<20)+1)
    rows.append(("byte-reader-preserves-one-MiB-bound",reject(lambda:suite.read_observation(base,root,{"logical":bad}))))
    need(len(rows) == 5, "five actual original byte-reader controls")
    return rows


def refusal_owner_controls(base, suite, originals, directory):
    directory.mkdir()
    cls = suite.native_api_class(types.SimpleNamespace(NativeAPI=object),originals)
    api = object.__new__(cls)
    api.base = base
    def row(name, raw, pointer=4096):
        fact=base.write_bytes(directory/name,raw)
        return dict(owner=dict(pointer=pointer,length=len(raw),live=1,identity=base.identity(raw)),
                    owner_file=fact)
    a=row("a.bin",b"source-fixture")
    b=row("b.bin",b"source-fixture")
    need(api.require_refusal_owner(a,b) is True, "actual full-file identity equality on controlled source bytes")
    rows=[("refusal-Owner-source-full-equality",dict(controlled_bytes_are_not_Owner=True,actual_file_IO=True))]
    c=copy.deepcopy(b);c["owner"]["pointer"]=8192
    rows.append(("refusal-Owner-source-rejects-pointer-change",reject(lambda:api.require_refusal_owner(a,c))))
    c=row("changed.bin",b"source-fixturf")
    rows.append(("refusal-Owner-source-rejects-byte-change",reject(lambda:api.require_refusal_owner(a,c))))
    c=row("replaced.bin",b"source-fixture")
    Path(c["owner_file"]["path"]).write_bytes(b"source-fixturf")
    rows.append(("refusal-Owner-source-rejects-physical-mutation",reject(lambda:api.require_refusal_owner(a,c))))
    return rows


def run(root, I, input_pin, output):
    root,output = Path(root).absolute(),Path(output).absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "actual isolated CPython3.12 -I -S -B")
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and output.resolve() == output and not output.is_relative_to(root)
         and not output.exists() and not output.is_symlink(), "fresh separate actual SOURCE output")
    output.mkdir(parents=True,exist_ok=False)
    base_raw,unused = whole(root/PHYSICAL["path"])
    need(identity(base_raw) == wanted(PHYSICAL), "exact original complete physical reader")
    base = source_module(base_raw,root/PHYSICAL["path"],"logical_original_physical")
    inputs = base.Inputs()
    report = dict(schema="heptatorch.public-logical.finite-collector-source.v1",status="ENTERED",
        fixture=input_pin,actual_CPython=True,source_only=True,composition_is_HELD=True,
        complete_admitted_composition=None,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,Runtime_constructed=False,Tensor_constructed=False,
        Owner_constructed=False,source_predictions_used_as_oracle=False,
        numerical_qualification_claimed=False,old_ATen_qualification_transferred=False,
        full_domain_qualification=False,controls=[],compiled=[],complete_retention_errors=[])
    primary = None
    def passed(name, detail):
        report["controls"].append(dict(name=name,status="PASS",native_execution=False,detail=detail))
    try:
        need(I["schema"] == SCHEMA and I["status"] == "HELD_SOURCE_ONLY_PENDING_EXPLICIT_COMPOSITION"
             and I["admitted_composition"] is None and I["child_timeout_seconds"] == 600
             and I["native_children_per_family"] == 2 and I["reference_children_per_family"] == 1,
             "explicit SOURCE-only finite scope and original budgets")
        registry = {pin["path"]:pin for pin in I["files"]}
        need(len(registry) == len(I["files"]) == I["complete_file_count"]
             and registry[SELF_PATH] == I["programs"]["source_controls"]
             and Path(__file__).absolute() == root/SELF_PATH
             and registry[PHYSICAL["path"]] == PHYSICAL,
             "entire fixed source registry and actual current SOURCE program")
        def read(pin):
            need(type(pin) is dict and set(pin) == PIN_FIELDS and registry.get(pin["path"]) == pin,
                 "complete declared fixed input")
            part = PurePosixPath(pin["path"])
            need(not part.is_absolute() and str(part) == pin["path"] and ".." not in part.parts
                 and "\\" not in pin["path"], "canonical complete repository-relative path")
            raw = inputs.read(root/pin["path"],pin)
            need(identity(raw) == wanted(pin), "all three whole-file identities "+pin["path"])
            return raw
        input_raw=inputs.read(root/input_pin["path"],input_pin)
        need(identity(input_raw) == wanted(input_pin) and decode(input_raw) == I,
             "whole exact current SOURCE input")
        for pin in I["files"]:
            data = read(pin)
            if pin["path"].endswith(".py"):
                compile(data,pin["path"],"exec",dont_inherit=True,optimize=0)
                report["compiled"].append(pin)
        report["complete_inputs_before"] = copy.deepcopy(inputs.rows)
        report["complete_file_count"] = len(I["files"])
        report["complete_python_count"] = len(report["compiled"])
        need(report["complete_python_count"] == I["complete_python_count"], "exact complete compile census")
        modules = {role:source_module(read(I["programs"][role]),root/I["programs"][role]["path"],
                                      "logical_source_"+role)
                   for role in ("case_contract","suite","stopped_output_verifier","driver","binding_contract")}
        frontend = source_module(read(I["frontend_source_program"]),root/I["frontend_source_program"]["path"],
                                 "logical_unchanged_frontend_source")
        frontend_input = decode(read(I["frontend_source_input"]))
        component = frontend.verify_component(frontend_input,read)
        passed("complete-current-frontend-source-route",
               dict(component=I["frontend_component"],current_Runtime_methods_replaced=False,
                    entire_prior_source_verifier_called=True))
        proof = decode(read(I["program_derivation"]))
        passed("complete-program-forward-inverse-and-regions",verify_routes(read,proof))
        parent = modules["driver"].original(root)
        need(parent.__file__ == str(root/modules["driver"].PARENT["path"])
             and modules["driver"].PARENT == I["original_custody_driver"],
             "complete original custody parent loaded without construction")
        passed("complete-original-custody-parent-import",
               dict(pin=I["original_custody_driver"],Runtime_constructed=False,actual_Torch=False))
        fixture_proof = decode(read(I["fixture_derivation"]))
        observations = {}
        report["numeric_fixtures"] = {}
        for key,plan_pin in I["plans"].items():
            plan = decode(read(plan_pin))
            original = modules["suite"].load_originals(read,plan)
            observations[key] = original
            fixture_pin = I["numeric_fixtures"][key]
            fixture = decode(read(fixture_pin))
            need(fixture["status"] == "HELD_PENDING_CANONICAL_PROFILE_AND_TRACKED_REFUSAL_BINDING"
                 and fixture["composition"] is None and fixture["public_source_fixture"] is None
                 and fixture["owner_source"] is None and fixture["common_build_fixture"] is None
                 and fixture["plan"] == plan_pin
                 and fixture["paired_cases_per_child"] == plan["paired_case_count"]
                 and fixture["native_empty_Owner_checks_per_child"] == plan["native_empty_Owner_checks_per_child"]
                 and fixture["files"][:len(I["retained_parent_files"])] == I["retained_parent_files"]
                 and fixture["child_timeout_seconds"] == 600,
                 "complete separate HELD numeric fixture and whole unchanged original input prefix")
            fixture_route = verify_fixture_route(read,fixture_proof,key,fixture_pin,I["retained_parent_files"])
            report["numeric_fixtures"][key] = fixture_pin
            passed("complete-plan-"+key.replace("/","-"),
                   dict(plan=plan_pin,complete_fixture_route=fixture_route,family=plan["family"],operation=plan["operation"],
                        original_recipe_count=plan["public_recipe_count"],
                        actual_public_calls_planned=plan["paired_case_count"],
                        entire_original_case_objects_retained=True,native_execution=False,
                        argument_outcomes=[dict(name=row["name"],outcome=row["argument_outcome"])
                                           for index,row in original["selected"]]))
        first = next(iter(observations.values()))
        need(first["literal"]["input_file_count"] == 23 and first["literal"]["input_bytes"] == 131192,
             "all23 original literal binary inputs were actually read completely")
        passed("whole23-original-half-inputs",dict(files=23,bytes=131192,all_three_identities_recomputed=True,
                                                 output_oracle_present=False))
        need(all(row["literal"]["original_populations"] ==
                 {"logical147":147,"public_f64_192":192,"half264":264} for row in observations.values()),
             "all original complete populations retained separately")
        passed("all-original147-192-264-populations-retained",
               dict(original_populations={"logical147":147,"public_f64_192":192,"half264":264},
                    original_ATen_comparators_modified=False,old_qualification_transferred=False,
                    original_public_recipe_calls_planned=768,new_parser_calls_planned=72))
        for operation in ("any","all"):
            original = observations[operation+"/public_parser"]
            for form in ("tensor","functional"):
                passed("actual-source-forwarding-"+operation+"-"+form,
                       source_forwarding(modules["suite"],original,form))
        wire = source_module(read(I["wire_protocol"]),root/I["wire_protocol"]["path"],"logical_original_wire_source")
        need(wire.MIB == 1<<20, "unchanged original protocol limit")
        protocol = modules["stopped_output_verifier"].logical_frame_source_controls(wire,modules["case_contract"])
        for row in protocol["controls"]:
            passed("protocol-"+row["name"],row)
        class Forbidden:
            def __getattribute__(self,name):
                raise AssertionError("HELD path touched forbidden resource "+name)
            def __fspath__(self):
                raise AssertionError("HELD path requested filesystem conversion")
        trap = Forbidden()
        held = (
            ("held-admitted-before-filesystem",lambda:modules["driver"].admitted()),
            ("held-load-before-filesystem",lambda:modules["driver"].load(trap,trap)),
            ("held-child-before-filesystem",lambda:modules["driver"].child(trap)),
            ("held-collect-before-filesystem",lambda:modules["driver"].collect(trap)),
            ("held-binding-None",lambda:modules["binding_contract"].require_composition()),
            ("held-binding-old-profile-refused",lambda:modules["binding_contract"].require_composition(
                dict(profile="public4019-predicate-extension-owner-candidate-v1"))))
        need(modules["driver"].ADMITTED_COMPOSITION is None
             and modules["driver"].SOURCE is None
             and modules["binding_contract"].ADMITTED_COMPOSITION is None,
             "all actual numeric admission constants remain explicitly unbound")
        for name,action in held:
            passed(name,reject(action))
        for name,detail in readback_file_controls(base,modules["suite"],output/"byte-reader-controls"):
            passed(name,detail)
        for name,detail in refusal_owner_controls(base,modules["suite"],first,output/"refusal-source-controls"):
            passed(name,detail)
        expected_status = first["reference_status"]
        need(expected_status(dict(accepted=False,error=dict(type="IndexError",
            message="Dimension out of range (expected to be in range of [-2, 1], but got 2)"))) == 2,
             "whole original strict range classifier")
        passed("original-error-range-mapping",dict(native_status=2,actual_error_is_source_fixture=True))
        need(expected_status(dict(accepted=False,error=dict(type="RuntimeError",
            message="dim 0 appears multiple times in the list of dims"))) == 7,
             "whole original exact duplicate classifier")
        passed("original-error-duplicate-mapping",dict(native_status=7,actual_error_is_source_fixture=True))
        passed("original-error-unmapped-rejected",reject(
            lambda:expected_status(dict(accepted=False,error=dict(type="RuntimeError",message="unrelated failure"))),
            kinds=(AssertionError,)))
        emitter = source_module(read(I["original_emitter"]),root/I["original_emitter"]["path"],
                                "logical_original_bounded_emitter")
        need(emitter.LIMIT == 2*1024*1024, "unchanged total console bound")
        emitter.controls(output)
        emitter_raw,emitter_fact = base.whole(output/"emitter-source-controls/report.json")
        emitter_report = decode(emitter_raw)
        need(emitter_report["status"] == "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
             and emitter_report["passed_controls"] == 2 and emitter_report["actual_native"] is False
             and emitter_report["actual_Torch"] is False, "both complete original real-file emitter controls")
        for row in emitter_report["controls"]:
            passed("emitter-"+row["name"],dict(control=row,complete_report=emitter_fact))
        names = [row["name"] for row in report["controls"]]
        need(names == I["control_names"] and len(names) == len(set(names)) == I["control_count"],
             "all exact SOURCE controls without duplicate, missing or substituted entries")
        report["passed_controls"] = len(names)
        report["complete_original_plan_sources"] = I["original_case_sources"]
        report["complete_new_program_routes"] = proof["routes"]
        report["status"] = STATUS
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_LOGICAL_COLLECTOR_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            report["complete_original_inputs_after"] = inputs.recheck()
            report["all_complete_inputs_unchanged"] = True
            if "complete_inputs_before" in report:
                need(report["complete_inputs_before"] == report["complete_original_inputs_after"],
                     "same complete physical registry before and after all SOURCE controls")
        except BaseException as error:
            report["complete_retention_errors"].append(error_record(error))
            report["status"] = "FAIL_LOGICAL_COLLECTOR_SOURCE"
            if primary is None:
                primary = error
            else:
                primary.add_note("complete SOURCE input retention also failed: "+repr(error))
        report["primary_present"] = primary is not None
        try:
            fact=base.write(output/"source-report.json",report)
            saved,actual=base.whole(output/"source-report.json")
            need(actual == fact and saved == base.encode(report)
                 and base.encode(base.decode(saved)) == saved,
                 "entire final SOURCE report physical and serialized readback")
            gate = dict(schema="heptatorch.public-logical.finite-collector-source-gate.v1",
                status=report["status"],source_input=input_pin,complete_report=fact,
                passed_controls=report.get("passed_controls",0),control_names=[row["name"] for row in report["controls"]],
                complete_file_count=report.get("complete_file_count"),complete_python_count=report.get("complete_python_count"),
                source_only=True,composition_is_HELD=True,actual_native=False,actual_Torch=False,
                actual_HIA_compiler=False,primary_present=report["primary_present"],
                complete_retention_errors=report["complete_retention_errors"],
                old_ATen_qualification_transferred=False,full_domain_qualification=False)
            gate_fact=base.write(output/"source-gate.json",gate)
            need(base.whole(output/"source-gate.json")[1] == gate_fact, "whole small gate readback")
        except BaseException as error:
            if primary is None:
                primary=error
            else:
                primary.add_note("complete SOURCE report retention also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],source_only=True,composition_is_HELD=True,
                          passed_controls=report["passed_controls"],actual_native=False,actual_Torch=False),
                     sort_keys=True),flush=True)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--input-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    root=args.repository.absolute()
    raw,fact=whole(args.input)
    need(identity(raw)["sha256"] == args.input_sha256, "exact explicit SOURCE input digest")
    path=args.input.absolute()
    need(path == root/"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/source-input.json",
         "exact isolated SOURCE input path")
    pin=dict(path=path.relative_to(root).as_posix(),**identity(raw))
    return run(root,decode(raw),pin,args.output)


PHYSICAL = {"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"}

if __name__ == "__main__":
    main()


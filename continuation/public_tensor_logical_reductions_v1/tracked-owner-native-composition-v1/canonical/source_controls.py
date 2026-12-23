"""Actual CPython SOURCE controls for a separately HELD logical/tracked composition.

This program verifies source relations and executes fail-closed admission controls.
It cannot admit a native Runtime, launch HIA/Torch, or qualify numerical results.
"""
import argparse
import ast
import builtins
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/"
HELD_REASON = "HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"
REPORT_SCHEMA = "heptatorch.public-logical.complete-held-native-composition-source.v1"
PASS_STATUS = "PASS_ACTUAL_HELD_LOGICAL_NATIVE_COMPOSITION_SOURCE_ONLY"
MAXIMUM_SOURCE_BYTES = 64 * 1024 * 1024
EMPTY_ORIGINAL_PIN = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/ancestry/half264/inputs/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.bin","blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"}''')
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
EVIDENCE_KEYS = (
    "historical123_complete_original_reports", "current_common_SOURCE_complete_report",
    "current_logical_SOURCE_complete_report", "current_tracked_SOURCE_complete_report",
    "new_canonical_SOURCE_complete_report", "two_cold_build_complete_report",
    "current_native_admission", "current_finite_numeric_qualification")

def need(value, message):
    if not value:
        raise ValueError("held logical/native SOURCE: " + message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON keys")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON constant")))

def checked_pin(pin):
    need(type(pin) is dict and set(pin) == PIN_FIELDS, "exact complete source pin")
    rel = pin["path"]
    need(type(rel) is str and rel and not rel.startswith("/")
         and all(part not in ("", ".", "..") for part in rel.split("/"))
         and "\\" not in rel and PurePosixPath(rel).as_posix() == rel,
         "canonical relative source path")
    need(type(pin["bytes"]) is int and pin["bytes"] <= MAXIMUM_SOURCE_BYTES
         and (pin["bytes"] > 0 or pin == EMPTY_ORIGINAL_PIN),
         "exact nonnegative bounded source byte count including fixed original empty binary")
    for key, count in (("blob_sha", 40), ("sha256", 64)):
        value = pin[key]
        need(type(value) is str and len(value) == count
             and all(char in "0123456789abcdef" for char in value), "complete lower-case identity")
    return pin

def physical(path, maximum):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete regular source file")
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    def facts(item):
        return {key: getattr(item, key) for key in fields}
    observed = path.lstat()
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum and facts(observed) == facts(before),
             "bounded single-link original source file")
        raw = stream.read(maximum + 1)
        need(stream.read(1) == b"" and len(raw) == before.st_size, "whole source EOF")
        after = os.fstat(stream.fileno())
    need(facts(before) == facts(after) == facts(path.lstat())
         and path.resolve(strict=True) == path and not path.is_symlink(),
         "all physical custody fields unchanged through complete read")
    return raw, dict(path=str(path), identity=identity(raw), physical=facts(after))

def load_module(pin, read, name):
    raw = read(pin)
    module = types.ModuleType(name)
    module.__file__ = pin["path"]
    exec(compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(pin) == raw, "complete imported module remains unchanged")
    return module

def expect_error(name, action, expected, message_fragment, rows):
    try:
        action()
    except expected as error:
        need(message_fragment in str(error), "specific intended rejection: " + name)
        rows.append(dict(name=name, status="PASS", error_type=type(error).__name__,
            complete_error=str(error), complete_traceback="".join(traceback.format_exception(error))))
    else:
        raise ValueError("required rejection did not occur: " + name)

def method_node(raw, class_name, name):
    tree = ast.parse(raw)
    if class_name is None:
        matches = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    else:
        classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name]
        need(len(classes) == 1, "one exact complete source class")
        matches = [node for node in classes[0].body
                   if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(matches) == 1, "one exact complete source method")
    return matches[0]

def exact_ast_callable(raw, path, class_name, name, extra):
    node = method_node(raw, class_name, name)
    need(not node.decorator_list, "guarded entry has no source decorators")
    tree = ast.Module(body=[copy.deepcopy(node)], type_ignores=[])
    ast.fix_missing_locations(tree)
    namespace = {"__builtins__": {"RuntimeError": RuntimeError}, **extra}
    exec(compile(tree, path, "exec", dont_inherit=True, optimize=0), namespace)
    lines = raw.splitlines(keepends=True)
    body = b"".join(lines[node.lineno - 1:node.end_lineno])
    return namespace[name], dict(program=path, complete_definition=identity(body),
        execution_mode="exact full AST function body; not whole Runtime construction")

def native_guard_controls(I, read, verifier, qualifier, stage):
    rows, accesses = [], []
    class Poison:
        def __getattribute__(self, name):
            accesses.append(name)
            raise AssertionError("HELD entry inspected an argument or resource")
        def __bool__(self):
            accesses.append("bool")
            raise AssertionError("HELD entry inspected argument truth")
        def __fspath__(self):
            accesses.append("fspath")
            raise AssertionError("HELD entry inspected an argument path")
    poison = Poison()
    entries = [
        ("qualifier.admit", qualifier.admit, 5),
        ("qualifier.complete-retained-admit", qualifier._complete_logical_tracked_native_admit, 5),
        ("stage.stage_candidate", stage.stage_candidate, 6),
        ("stage.load_candidate", stage.load_candidate, 7),
        ("stage.execute_public_package", stage.execute_public_package, 7),
        ("stage.main", stage.main, 0)]
    for name, function, count in entries:
        expect_error(name, lambda f=function, n=count: f(*([poison] * n)),
                     RuntimeError, HELD_REASON, rows)
        need(not accesses, "complete callable rejects before argument or resource access")
        rows[-1]["execution_mode"] = "whole imported program and complete guarded callable"
    raw = read(I["programs"]["runtime_candidate"])
    ctor, fact = exact_ast_callable(raw, I["programs"]["runtime_candidate"]["path"],
                                   "Runtime", "__init__", {})
    expect_error("Runtime.__init__ exact full AST HELD", lambda: ctor(poison, poison,
        dtype_runtime=poison, repository=poison), RuntimeError, HELD_REASON, rows)
    rows[-1]["definition"] = fact
    need(not accesses, "Runtime constructor first statement refuses before argument inspection")
    namespace = {"__name__": "__main__", "__builtins__": {"RuntimeError": RuntimeError}}
    stage_raw = read(I["programs"]["stage_package"])
    expect_error("stage script before imports", lambda: exec(compile(stage_raw,
        I["programs"]["stage_package"]["path"], "exec", dont_inherit=True, optimize=0), namespace),
        RuntimeError, HELD_REASON, rows)
    need(not any(name in namespace for name in ("argparse", "Path", "sys", "types")),
         "entire stage script refuses before imports")
    rows[-1]["supplied_builtin_names"] = ["RuntimeError"]
    for name, value in (("absent", None), ("forged-complete", {key: {"status": "PASS"} for key in EVIDENCE_KEYS})):
        expect_error("activation boundary " + name, lambda v=value: verifier.require_current_activation(v),
                     RuntimeError, HELD_REASON, rows)
    common_reason = I["common_held_reason"]
    for role in ("prepare", "build", "gate"):
        pin = I["programs"][role]
        complete = read(pin)
        namespace = {"__name__": "__main__", "__builtins__": {"RuntimeError": RuntimeError}}
        expect_error("common " + role + " script before imports", lambda r=complete, p=pin, n=namespace:
            exec(compile(r, p["path"], "exec", dont_inherit=True, optimize=0), n),
            RuntimeError, common_reason, rows)
        need(not any(name in namespace for name in ("HERE", "ROOT", "NATIVE", "C", "argparse", "Path")),
             "original complete common script stays HELD before imports")
    for role, name, count in (("prepare", "main", 0), ("build", "main", 0),
                              ("gate", "main", 0), ("build", "admit_candidate", 6),
                              ("build", "native", 6)):
        pin = I["programs"][role]
        function, fact = exact_ast_callable(read(pin), pin["path"], None, name,
                                            {"HELD_REASON": common_reason})
        expect_error("common " + role + "." + name + " exact full AST HELD",
            lambda f=function, n=count: f(*([poison] * n)), RuntimeError, common_reason, rows)
        rows[-1]["definition"] = fact
        need(not accesses, "complete common API body refuses before resource access")
    need(len(rows) == 18 and not accesses, "all18 complete retained and current HELD rejection controls")
    return rows

def empty_binary_boundary_controls():
    rows=[]
    need(checked_pin(dict(EMPTY_ORIGINAL_PIN))==EMPTY_ORIGINAL_PIN,
         "exact original empty binary path and all three identities accepted")
    rows.append(dict(name="exact-original-empty-binary-pin",status="PASS",pin=EMPTY_ORIGINAL_PIN))
    for field,value in (("path",EMPTY_ORIGINAL_PIN["path"]+".other"),
                        ("blob_sha","0"*40),("sha256","0"*64)):
        pin=dict(EMPTY_ORIGINAL_PIN)
        pin[field]=value
        expect_error("reject-zero-byte-"+field,lambda p=pin:checked_pin(p),ValueError,
                     "exact nonnegative bounded source byte count",rows)
    need(len(rows)==4,"only the exact original empty binary exception")
    return rows

def binding_rejection_controls(I, read, verifier):
    rows = []
    mutations = [
        ("legacy-admission-schema", lambda value: value["profile_contract"].update(
            admission_schema="heptatorch.public-logical-reductions.tracked-owner-complete-native-admission.v1")),
        ("legacy-source-profile", lambda value: value["profile_contract"].update(
            runtime_profile="public4019-logical-tracked-owner-source-candidate-v1")),
        ("wrong-common-fixture", lambda value: value.update(common_build_fixture=value["owner_component"])),
        ("no-tracked-Owner", lambda value: value.update(owner_source=value["floating_owner_ancestor"])),
        ("missing-history-refusal", lambda value: value["whole_public_refusal_owner_scope"].update(
            requires_grad_and_history_present_not_omitted=False)),
        ("drop-metadata-opcode96", lambda value: value["whole_public_refusal_owner_scope"].update(
            metadata_opcodes=[13])),
        ("supplied-admission-object", lambda value: value.update(admitted_composition={"status": "PASS"})),
        ("native-execution-enabled", lambda value: value.update(native_execution_enabled=True))]
    for name, mutate in mutations:
        candidate = copy.deepcopy(I)
        mutate(candidate)
        expect_error(name, lambda value=candidate: verifier.verify(value, read), ValueError,
                     "one explicit complete held current canonical/common/profile composition", rows)
    missing = copy.deepcopy(I)
    plan = next(row["pin"] for row in verifier.FIXED["finite_text_inputs"]
                if row["role"] == "plan:any/logical147")
    missing["files"] = [pin for pin in missing["files"] if pin["path"] != plan["path"]]
    expect_error("omit-one-original-finite-plan", lambda: verifier.verify(missing, read), ValueError,
                 "all original and current source dependencies registered", rows)
    target = I["programs"]["runtime_candidate"]
    def corrupt(pin):
        raw = read(pin)
        return raw + b"\n" if pin == target else raw
    expect_error("changed-runtime-complete-body", lambda: verifier.verify(I, corrupt), ValueError,
                 "complete source three identities", rows)
    need(len(rows) == 10, "all10 explicit negative source binding controls")
    return rows

def run(root, fixture_path, fixture_sha256, report):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and os.uname().machine == "x86_64"
         and sys.flags.isolated == 1 and sys.flags.no_site and sys.dont_write_bytecode and __debug__
         and not sys.flags.optimize, "isolated unoptimized CPython3.12 Linux x86_64")
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical source checkout")
    need(Path.cwd().resolve(strict=True) == root, "exact repository working directory for complete source modules")
    fixture_path = Path(fixture_path).absolute()
    need(fixture_path == root / (PREFIX + "fixture-input.json"), "one exact current fixture path")
    raw, fixture_fact = physical(fixture_path, MAXIMUM_SOURCE_BYTES)
    need(hashlib.sha256(raw).hexdigest() == fixture_sha256, "complete caller fixed fixture SHA256")
    I = decode(raw)
    fixture_pin = dict(path=PREFIX + "fixture-input.json", **identity(raw))
    registry = {}
    for pin in I["files"]:
        checked_pin(pin)
        need(pin["path"] not in registry, "unique complete fixed source registry")
        registry[pin["path"]] = pin
    cache, before = {}, {}
    compiled = []
    def read(pin):
        checked_pin(pin)
        need(registry.get(pin["path"]) == pin, "exact registered immutable source request")
        if pin["path"] not in cache:
            body, fact = physical(root / pin["path"], MAXIMUM_SOURCE_BYTES)
            need(identity(body) == wanted(pin), "whole physical source three identities")
            cache[pin["path"]], before[pin["path"]] = body, fact
        return cache[pin["path"]]
    for pin in registry.values():
        body = read(pin)
        if pin["path"].endswith(".py"):
            compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(Path(__file__).absolute().resolve(strict=True) ==
         root / I["programs"]["source_controls"]["path"], "exact source control executable path")
    need(read(I["programs"]["source_controls"]) ==
         physical(__file__, MAXIMUM_SOURCE_BYTES)[0], "whole current control program executes")
    verifier = load_module(I["programs"]["package_verifier"], read, "held_logical_complete_verifier")
    proof, original_loading_base, candidate_runtime = verifier.verify(I, read)
    need(proof["source_verifier_status"] == "PASS_COMPLETE_HELD_NATIVE_COMPOSITION_SOURCE"
         and original_loading_base == read(I["runtime_base"])
         and candidate_runtime == read(I["programs"]["runtime_candidate"]),
         "complete old installed loader and new candidate verified independently")
    qualifier = load_module(I["programs"]["qualifier"], read, "held_logical_complete_qualifier")
    stage = load_module(I["programs"]["stage_package"], read, "held_logical_complete_stager")
    need(qualifier.FIXED == I["qualifier_fixed_contract"]
         and qualifier.PUBLIC == I["qualifier_public_contract"]
         and qualifier.FIXED["main"]["external_calls"] == 31889
         and qualifier.FIXED["main"]["all_calls"] == 45478
         and qualifier.FIXED["probe"]["external_calls"] == 31896,
         "complete native qualifier rebinds tracked current common including original probe")
    need(verifier.ADMITTED_COMPOSITION is None
         and I["required_actual_evidence"] == {key: (verifier.FIXED["historical123_manifest"]
             if key == "historical123_complete_original_reports" else None) for key in EVIDENCE_KEYS}
         and I["common_SOURCE_attempt"]["status"] == "FAILED_COMMON_PIPELINE_SOURCE",
         "failed common attempt and absent activation evidence remain explicit")
    guards = native_guard_controls(I, read, verifier, qualifier, stage)
    negatives = binding_rejection_controls(I, read, verifier)
    empty_controls = empty_binary_boundary_controls()
    binding_pin = next(row["pin"] for row in verifier.FIXED["finite_text_inputs"]
                       if row["role"] == "binding_contract")
    binding = load_module(binding_pin, read, "unchanged_logical_finite_binding")
    finite_rejections = []
    expect_error("original finite default remains unadmitted", binding.require_composition,
                 ValueError, "no canonical/profile/native composition is admitted", finite_rejections)
    expect_error("original finite incomplete supplied composition",
                 lambda: binding.require_composition({"schema": "heptatorch.public-logical.complete-finite-composition.v1"}),
                 ValueError, "one explicitly versioned complete public logical profile", finite_rejections)
    after = {}
    for pin in registry.values():
        body, fact = physical(root / pin["path"], MAXIMUM_SOURCE_BYTES)
        need(body == cache[pin["path"]] and fact == before[pin["path"]],
             "every original and candidate source byte and physical field unchanged after controls")
        after[pin["path"]] = fact
    need(physical(fixture_path, MAXIMUM_SOURCE_BYTES) == (raw, fixture_fact),
         "entire canonical fixture unchanged after all controls")
    report.update(status=PASS_STATUS, actual_CPython=True, actual_file_IO=True,
        fixture=fixture_pin, fixture_custody=fixture_fact, repository=str(root), cwd=str(Path.cwd()),
        complete_fixed_file_count=len(registry), complete_fixed_Python_file_count=len(compiled),
        complete_source_bytes=sum(pin["bytes"] for pin in registry.values()),
        complete_source_relation_proof=proof,
        complete_inputs_before=before, complete_inputs_after=after,
        whole_program_compilation=compiled, held_native_entry_controls=guards,
        negative_binding_controls=negatives, original_finite_binding_controls=finite_rejections,
        exact_empty_binary_boundary_controls=empty_controls,
        executed_guard_and_rejection_controls=len(guards)+len(negatives)+len(finite_rejections)+len(empty_controls),
        complete_original_binary_inputs=[dict(pin=pin,fact=after[pin["path"]])
            for pin in registry.values() if pin["path"].startswith(
                "continuation/public_tensor_logical_reductions_v1/native-qualification-v1/ancestry/half264/inputs/")],
        original_complete_finite_counts=verifier.FIXED["finite_counts"],
        original_complete_native_source_predictions=verifier.FIXED["native_counts"],
        whole_public_refusal_owner_scope=verifier.FIXED["refusal_scope"],
        common_SOURCE_attempt=I["common_SOURCE_attempt"],
        current_required_actual_evidence=I["required_actual_evidence"],
        actual_original322_method_controls_reexecuted=False,
        current_complete_original_finite_helpers_and_plans_preserved=True,
        complete_Runtime_constructor_executed=False,
        exact_complete_Runtime_constructor_AST_guard_executed=True)
    return report

def write_complete(path, value):
    raw = (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    need(decode(raw) == value, "report already consists solely of exact JSON values")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete exclusive report write")
        stream.flush()
        os.fsync(stream.fileno())
    stored, fact = physical(path, MAXIMUM_SOURCE_BYTES)
    need(stored == raw and decode(stored) == value, "whole original report bytes and JSON readback")
    return fact

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--fixture", required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root, output = Path(args.repository).absolute(), Path(args.output).absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink() and output != root and root not in output.parents,
         "fresh canonical output directory outside the checkout")
    output.mkdir()
    report = dict(schema=REPORT_SCHEMA, status="FAIL_HELD_LOGICAL_NATIVE_COMPOSITION_SOURCE",
        error=None, composition_is_HELD=True, native_admission_granted=False,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        actual_Runtime_or_Tensor_Owner_operations=False, numerical_comparators_executed=False,
        old_qualification_transferred=False, full_PyTorch_qualification=False)
    exit_code = 1
    try:
        run(root, args.fixture, args.fixture_sha256, report)
        exit_code = 0
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error),
                              complete_traceback="".join(traceback.format_exception(error)))
    fact = write_complete(output / "source-report.json", report)
    print(json.dumps(dict(schema="heptatorch.complete-held-native-source-report-receipt.v1",
        status=report["status"], original_report=fact, actual_native=False), sort_keys=True))
    return exit_code

if __name__ == "__main__":
    raise SystemExit(main())

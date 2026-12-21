#!/usr/bin/env python3
"""Finite CPython SOURCE controls for the explicit3991 reporting successor.
No complete HIA gate, compiler, native, Torch, job log, or actual payload runs.
"""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
PINS = {"checker":{"path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/check_source_imports.py","blob_sha":"cfac4ae1d1baa11ed7b830ecdb4420367b2a70bd","bytes":37330,"sha256":"baf3abbcc305e4f9977e64d1c868cf03cf51f2d62d264bd85fdf102a3db22c79"},"contract":{"path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/contract_imports.json","blob_sha":"56ecec480c1a2f30fec7bf6eee2bb917b3f8557b","bytes":88763,"sha256":"daf3dd1f0fe646bade889833a6ee2e1c58e2f65829d67c198850b2e1f4c11ce8"}}
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

def need(value, label):
    if not value:
        raise ValueError(label)

def read(pin):
    name = PurePosixPath(pin["path"])
    need(not name.is_absolute() and ".." not in name.parts and str(name) == pin["path"],
         "canonical complete SOURCE path")
    path = ROOT
    for part in name.parts:
        path /= part
        need(not path.is_symlink(), "nonsymlink SOURCE path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "whole regular SOURCE")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(
        getattr(before,k) == getattr(opened,k) == getattr(after,k) == getattr(final,k)
        for k in FIELDS), "whole SOURCE read and physical fields")
    got = dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())
    need(all(got[k] == pin[k] for k in got), "all three complete SOURCE identities")
    return raw

def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 -I -S -B")
    rows, seen = [], {}
    def accept(label, value):
        need(value,label)
        rows.append(dict(name=label,accepted=True,classification="CPYTHON_NON_NATIVE"))
    def refuse(label, function):
        try:
            function()
        except ValueError as error:
            rows.append(dict(name=label,rejected=True,exception=type(error).__name__,
                             message=str(error),classification="CPYTHON_NON_NATIVE"))
        else:
            raise ValueError("control accepted: " + label)
    def bind(pin):
        raw = read(pin)
        seen[pin["path"]] = pin
        return raw
    source_raw = read(PINS["checker"])
    S = types.ModuleType("actual3991_reporting_checker_control")
    S.__file__ = str(ROOT/PINS["checker"]["path"])
    exec(compile(source_raw,S.__file__,"exec",dont_inherit=True,optimize=0),S.__dict__)
    C = S.decode(read(PINS["contract"]))
    S.validate_contract(C)
    L, reporting, parent = S.report_dependencies(C,bind)
    accept("actual-reporting-module-selected",
           reporting.__file__ == str(ROOT/L.REPORTING_PARENT_CHECKER["path"]))
    accept("historical3963-contract-and-checker-retained",
           L.PARENT_CHECKER == C["immediate_parent_checker"]
           and L.PARENT_CONTRACT == C["immediate_parent_contract"]
           and reporting.CONTRACT == {k:L.PARENT_CONTRACT[k] for k in ("bytes","sha256")})
    accept("nested3960-explicit-counter-successor",
           reporting.REPORTING_PARENT_PROOF == L.REPORTING_PARENT_PROOF["parent_reporting_successor"]
           and reporting.REPORTING_PARENT_PROOF["exact_total_counter_edits"] == 3)
    expected = {p["path"] for p in (
        C["reporting_successor"]["historical_source_contract"],C["lineage"],
        C["immediate_parent_checker"],C["immediate_parent_contract"],
        L.REPORTING_PARENT_CHECKER,L.REPORTING_PARENT_INVERSE)}
    accept("all-six-real-report-dependency-paths",set(seen) == expected and len(expected) == 6)
    accept("historical-lineage-and-source-contract-inverse",
           C["reporting_successor"]["historical_paths_preserved"] is True
           and C["reporting_successor"]["historical_reports_rewritten"] is False)
    for label,pin in (
        ("changed-historical-source-contract",C["reporting_successor"]["historical_source_contract"]),
        ("changed-historical3963-checker",L.PARENT_CHECKER),
        ("changed-executed3963-checker",L.REPORTING_PARENT_CHECKER),
        ("changed-complete-seven-edit-inverse",L.REPORTING_PARENT_INVERSE)):
        def changed_bind(p, target=pin):
            raw = read(p)
            return raw+b"\n" if p["path"] == target["path"] else raw
        # These fixed-body adversaries deliberately return altered bytes to the
        # actual downstream inverse/identity predicates. They never call run().
        refuse(label,lambda b=changed_bind:S.report_dependencies(C,b))
    changed = copy.deepcopy(C)
    changed["reporting_successor"]["historical_reports_rewritten"] = True
    refuse("altered-reporting-contract",lambda:S.report_dependencies(changed,bind))

    tree = ast.parse(source_raw,filename=S.__file__)
    functions = {n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
    selected = [n for n in ast.walk(functions["validate_complete_source_report"])
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id == "need"
        and len(n.args) == 2 and isinstance(n.args[1],ast.Constant)
        and n.args[1].value == "explicit reporting source and complete current64 integer imports census"]
    need(len(selected) == 1,"one exact actual current census/provenance predicate")
    predicate = compile(ast.Expression(selected[0].args[0]),S.__file__,"eval",
                        dont_inherit=True,optimize=0)
    def actual_predicate(value):
        S.need(eval(predicate,{"__builtins__":__builtins__},{"value":value,"C":C}),
               "actual current reporting predicate")
    value = dict(reporting_successor=C["reporting_successor"],imports=7,
                 complete_unit_metrics=[dict(imports=3),dict(imports=4)])
    actual_predicate(value);accept("actual-integer-census-and-exact-provenance",True)
    for label, edit in (
        ("boolean-total",lambda v:v.update(imports=True)),
        ("old-array-total",lambda v:v.update(imports=["old-last-unit"])),
        ("wrong-integer-total",lambda v:v.update(imports=8)),
        ("wrong-reporting-proof",lambda v:v.update(reporting_successor={})),
    ):
        altered = copy.deepcopy(value); edit(altered)
        refuse(label,lambda v=altered:actual_predicate(v))

    layer_raw = read(C["lineage"])
    layer_tree = ast.parse(layer_raw,filename=str(ROOT/C["lineage"]["path"]))
    execute = next(n for n in layer_tree.body if isinstance(n,ast.FunctionDef)
                   and n.name == "execute_parent")
    calls = [n for n in ast.walk(execute) if isinstance(n,ast.Call)]
    proof_lines = [n.lineno for n in calls if isinstance(n.func,ast.Name)
                   and n.func.id == "validate_inverse_proof"]
    loader_lines = [n.lineno for n in calls if isinstance(n.func,ast.Name)
                    and n.func.id == "load_reporting_parent"]
    run_lines = [n.lineno for n in calls if isinstance(n.func,ast.Attribute)
                 and isinstance(n.func.value,ast.Name) and n.func.value.id == "original"
                 and n.func.attr == "run"]
    captures = [n.lineno for n in calls if isinstance(n.func,ast.Attribute)
                and isinstance(n.func.value,ast.Name) and n.func.value.id == "attempt"
                and n.func.attr == "update" and
                {k.arg for k in n.keywords} >= {"executed_checker","reporting_counter_successor"}]
    accept("full-source-inverse-and-executed-identity-before-parent-call",
           len(proof_lines) == len(loader_lines) == len(run_lines) == len(captures) == 1
           and proof_lines[0] < loader_lines[0] < captures[0] < run_lines[0])
    source_run = functions["run"]
    dep_lines = [n.lineno for n in ast.walk(source_run) if isinstance(n,ast.Call)
                 and isinstance(n.func,ast.Name) and n.func.id == "report_dependencies"]
    snapshot_lines = [n.lineno for n in ast.walk(source_run) if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id == "before" for t in n.targets)
        and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name)
        and n.value.func.id == "dict"]
    accept("new-dependencies-preloaded-before-complete-input-snapshot",
           len(dep_lines) == len(snapshot_lines) == 1 and dep_lines[0] < snapshot_lines[0])
    need(len(rows) == 17,"complete finite17-control population")
    print(json.dumps(dict(status="PASS_REPORTING_SUCCESSOR_FINITE_CPYTHON_NON_NATIVE",
        checks=len(rows),complete_controls=rows,complete_bound_paths=seen,
        actual_complete_HIA_SOURCE_executed=False,actual_compiler=False,
        actual_native=False,actual_Torch=False),sort_keys=True))

if __name__ == "__main__":
    main()

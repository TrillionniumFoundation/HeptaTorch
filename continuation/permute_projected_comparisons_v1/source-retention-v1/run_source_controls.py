#!/usr/bin/env python3
"""Actual file-I/O SOURCE controls using the fixed workflow's original guard.

All54 projected records are synthetic SOURCE fixtures. This script executes no
HIA, Owner, Torch, tensor arithmetic, numerical oracle, or native qualification.
"""
import argparse
import ast
import base64
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import traceback

INPUT_PIN = {"path":"continuation/permute_projected_comparisons_v1/source-retention-v1/complete-source-controls-input.json","blob_sha":"bd3891021e8c4edbb2b9a9f971d3b18296af17b0","bytes":3179,"sha256":"fbbd6d0a00211fc9ed983c7389411f470803db73ac262fdae4ba1f4908384ee5"}
MARKER = "HEPTATORCH_PERMUTE_COMPARISONS_V1 "
FIELDS = ("side", "ordinal", "name", "equal", "complete_native", "complete_Torch")
NAMES = (
    "match-complete54", "difference-complete54", "utf8-multipart-and-late-primary",
    "truncated53-refused", "reordered54-refused", "missing-projected-field-refused",
    "inconsistent-equality-flag-refused", "different-retained-return-refused",
    "wrong-module-bytes-isolated", "existing-output-isolated",
    "broken-console-isolated", "missing-end-refused", "corrupt-part-refused",
    "reordered-parts-refused",
)


def need(value, label):
    if not value:
        raise AssertionError(label)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def unique(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "unique complete JSON key")
            value[key] = item
        return value
    def invalid(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=invalid)


def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and not path.is_symlink(), "regular single-link complete SOURCE input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(tuple(getattr(s, key) for key in fields) ==
             tuple(getattr(before, key) for key in fields) for s in (opened, closed, after))
         and len(raw) == before.st_size, "complete stable SOURCE input")
    fact = identity(raw)
    if expected is not None:
        need(fact == {key: expected[key] for key in fact}, "whole triple SOURCE identity")
    return raw, fact


def write(path, raw):
    need(not path.exists() and not path.is_symlink(), "fresh complete control output")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "all control output bytes")
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(path)[0] == raw, "whole control output readback")
    return dict(path=str(path), **identity(raw))


def source(base, pin):
    relative = Path(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts,
         "fixed repository-relative source path")
    path = (base / relative).resolve(strict=True)
    need(path.is_relative_to(base), "fixed source remains in repository")
    return whole(path, pin)[0]


def snippet(raw):
    lines = raw.decode("utf-8").splitlines()
    starts = [i for i, line in enumerate(lines)
              if line == "          python3.12 -I -S -B - <<'PERMUTE_ACTUAL'"]
    ends = [i for i, line in enumerate(lines) if line == "          PERMUTE_ACTUAL"]
    need(len(starts) == len(ends) == 1 and starts[0] < ends[0],
         "one complete actual PERMUTE_ACTUAL heredoc")
    body = lines[starts[0] + 1:ends[0]]
    need(all(not line or line.startswith("          ") for line in body),
         "actual heredoc indentation")
    return "\n".join(line[10:] if line else "" for line in body) + "\n"


def one(tree, predicate, label):
    values = [node for node in ast.walk(tree) if predicate(node)]
    need(len(values) == 1, label)
    return values[0]


def compile_nodes(nodes, label):
    tree = ast.Module(body=copy.deepcopy(nodes), type_ignores=[])
    return compile(ast.fix_missing_locations(tree), label, "exec", dont_inherit=True, optimize=0)


def original_namespace(functions):
    namespace = dict(hashlib=hashlib, json=json, os=os, stat=stat, traceback=traceback,
                     Path=Path, gate={"checks": [], "fixture_sentinel": "unchanged SOURCE gate"})
    exec(compile_nodes(functions, "<actual-original-whole-and-need>"), namespace)
    return namespace


def guard_result(functions, guard, report):
    namespace = original_namespace(functions)
    namespace["report"] = report
    result = dict(accepted=False, checks=None, exception=None)
    try:
        exec(compile_nodes([guard], "<actual-original-MATCH-guard>"), namespace)
        result["accepted"] = True
    except BaseException as error:
        result["exception"] = dict(type_module=type(error).__module__,
            type_name=type(error).__qualname__, message=str(error),
            complete_traceback=traceback.format_exc())
    result["checks"] = copy.deepcopy(namespace["gate"]["checks"])
    return result


def comparable_guard(value):
    return dict(accepted=value["accepted"], checks=value["checks"],
                exception=None if value["exception"] is None else
                {key: value["exception"][key] for key in ("type_module", "type_name", "message")})


def make_report(pins, diagnostic, population, difference=False, long_unicode=False):
    checks = []
    for side in ("a", "b"):
        for item in population["cases"]:
            projection = dict(
                provenance="synthetic SOURCE fixture; never a native or Torch observation",
                fixed_case_name=item["name"],
                complete_values=dict(raw_F64_bit_lexemes=["8000000000000000", "7ff8000000000001"],
                                     unknown_nested=["雪🧪", {"kept": True, "empty": []}]),
                future_field={"unaltered": "保留完整字段\n" * (600 if long_unicode else 1)})
            reference = copy.deepcopy(projection)
            if difference and side == "b" and item["ordinal"] == 13:
                reference["complete_values"]["unknown_nested"][1]["kept"] = False
            checks.append(dict(side=side, ordinal=item["ordinal"], name=item["name"],
                equal=projection == reference, complete_native=projection, complete_Torch=reference,
                complete_native_original={"SOURCE_fixture_original": copy.deepcopy(projection)},
                complete_Torch_original={"SOURCE_fixture_original": copy.deepcopy(reference)}))
    status = "SEMANTIC_DIFFERENCE_OBSERVED" if difference else "MATCH_OBSERVED_DIAGNOSTIC_ONLY"
    native = dict(SOURCE_fixture_only=True,
                  complete_identity=identity(b"SOURCE fixture, not an executable image\n"))
    compared = dict(schema="heptatorch.permute.fixed27.diagnostic-comparison.v1",
        status=status, complete=True, counts=copy.deepcopy(diagnostic["counts"]),
        source=copy.deepcopy(diagnostic["candidate_source"]), native=native,
        complete_checks=checks, numeric_qualified=False, included_in_core61=False,
        old_populations_replaced=False, full_PyTorch_qualified=False,
        additional_original_envelope={"complete": ["未知字段", {"value": "unchanged"}]})
    report = dict(schema="heptatorch.permute.fixed27.actual-join.v1", status=status,
        primary_present=False, public_installation_contract=copy.deepcopy(pins["public"]),
        execution_contract={key: pins["scalar"][key] for key in ("bytes", "sha256")},
        diagnostic_contract={key: pins["diagnostic"][key] for key in ("bytes", "sha256")},
        source=copy.deepcopy(diagnostic["candidate_source"]), native=native,
        complete_populations=[dict(population="permute-fixed27", status=status,
                                   complete_comparison=compared)],
        complete_comparison_retention=dict(status="COMPLETE", primary_present=False,
            complete_checks=copy.deepcopy(checks), complete_return=copy.deepcopy(compared)))
    if long_unicode:
        report.update(status="FAIL", primary_present=True,
            complete_primary=dict(type_name="SOURCEFixtureLateFailure",
                message="原失败结论必须完整保留", complete_traceback="SOURCE fixture late primary\n" * 8))
    return report


def decode_transport(console):
    records = [decode(line[len(MARKER):].encode("utf-8"))
               for line in console.splitlines() if line.startswith(MARKER)]
    need(len(records) >= 3 and records[0]["kind"] == "begin"
         and records[-1]["kind"] == "end", "complete begin and terminal end markers")
    begin, end = records[0], records[-1]
    parts = records[1:-1]
    need(type(begin["part_count"]) is int and begin["part_count"] > 0
         and len(parts) == begin["part_count"] == end["part_count"]
         and begin["part_bytes_bound"] == 32768
         and begin["path"] == end["path"] == "complete-projected-comparisons.json",
         "whole ordered part population")
    offset = 0
    raw_parts = []
    for ordinal, part in enumerate(parts):
        need(part["kind"] == "part" and part["ordinal"] == ordinal
             and part["offset_bytes"] == offset and part["path"] == begin["path"],
             "complete part order and byte offset")
        raw = base64.b64decode(part["base64"], validate=True)
        need(identity(raw) == {key: part[key] for key in ("bytes", "sha256", "blob_sha")}
             and 0 < len(raw) <= begin["part_bytes_bound"],
             "whole exact part bytes and all three identities")
        if ordinal + 1 < len(parts):
            need(len(raw) == begin["part_bytes_bound"], "full nonfinal transport part")
        raw_parts.append(raw)
        offset += len(raw)
    raw = b"".join(raw_parts)
    need(identity(raw) == begin["complete_identity"] == end["complete_identity"]
         and offset == end["complete_bytes"], "entire terminal console payload identity")
    return raw, decode(raw), len(parts)


def damaged_console(console, kind):
    lines = console.splitlines()
    positions = [i for i, line in enumerate(lines) if line.startswith(MARKER)]
    need(len(positions) >= 4, "multipart actual transport available")
    if kind == "missing-end-refused":
        del lines[positions[-1]]
    elif kind == "corrupt-part-refused":
        at = positions[1]
        item = decode(lines[at][len(MARKER):].encode("utf-8"))
        raw = base64.b64decode(item["base64"], validate=True)
        item["base64"] = base64.b64encode(bytes([raw[0] ^ 1]) + raw[1:]).decode("ascii")
        lines[at] = MARKER + json.dumps(item, sort_keys=True)
    elif kind == "reordered-parts-refused":
        a, b = positions[1:3]
        lines[a], lines[b] = lines[b], lines[a]
    else:
        raise AssertionError("fixed transport refusal")
    return "\n".join(lines) + "\n"


class InterruptedConsole(io.StringIO):
    def __init__(self):
        super().__init__()
        self.part_writes = 0

    def write(self, value):
        if value.startswith(MARKER):
            self.part_writes += 1
            if self.part_writes == 2:
                raise OSError("SOURCE control: console interrupted before first complete part")
        return super().write(value)


def case(name, ordinal, output, module_raw, production, pins, diagnostic, population,
         functions, guard, capture):
    directory = output / ("case-%02d" % ordinal)
    directory.mkdir()
    workspace = directory / "checkout"
    module_path = workspace / production["path"]
    module_path.parent.mkdir(parents=True)
    source_raw = module_raw + (b"\n" if name == "wrong-module-bytes-isolated" else b"")
    write(module_path, source_raw)
    root = directory / "original-scope"
    root.mkdir()
    report = make_report(pins, diagnostic, population,
        difference=name == "difference-complete54",
        long_unicode=name == "utf8-multipart-and-late-primary")
    comparison = report["complete_populations"][0]["complete_comparison"]
    checks = comparison["complete_checks"]
    if name == "truncated53-refused":
        del checks[-1]
    elif name == "reordered54-refused":
        checks[0], checks[1] = checks[1], checks[0]
    elif name == "missing-projected-field-refused":
        del checks[0]["complete_native"]
    elif name == "inconsistent-equality-flag-refused":
        checks[0]["equal"] = not checks[0]["equal"]
    elif name == "different-retained-return-refused":
        report["complete_comparison_retention"]["complete_return"]["complete_checks"][0]["complete_Torch"]["future_field"]["unaltered"] = "changed only in retained return"
    if name == "existing-output-isolated":
        (root / "permute27-projected-comparisons").mkdir()
    original_raw = encode(report)
    input_fact = write(directory / "complete-SOURCE-fixture-report.json", original_raw)
    fact = {key: input_fact[key] for key in ("bytes", "sha256")}
    before_guard = guard_result(functions, guard, report)
    namespace = original_namespace(functions)
    namespace.update(root=root, report=report, fact=fact, PINS=pins, D=diagnostic, plan=population)
    before_gate = copy.deepcopy(namespace["gate"])
    stream = InterruptedConsole() if name == "broken-console-isolated" else io.StringIO()
    previous = os.environ.get("GITHUB_WORKSPACE")
    try:
        os.environ["GITHUB_WORKSPACE"] = str(workspace)
        with contextlib.redirect_stdout(stream):
            exec(compile_nodes([capture], "<actual-workflow-retention-block>"), namespace)
    finally:
        if previous is None:
            os.environ.pop("GITHUB_WORKSPACE", None)
        else:
            os.environ["GITHUB_WORKSPACE"] = previous
    console = stream.getvalue()
    console_fact = write(directory / "complete-capture-console.txt", console.encode("utf-8"))
    need(encode(report) == original_raw and namespace["gate"] == before_gate,
         "actual capture never changes original report or gate")
    after_guard = guard_result(functions, guard, report)
    need(comparable_guard(before_guard) == comparable_guard(after_guard),
         "actual original MATCH guard accepted/rejected identically")
    write(directory / "complete-original-guard-before.json", encode(before_guard))
    write(directory / "complete-original-guard-after.json", encode(after_guard))
    capture_refusals = set(NAMES[3:11])
    failure_path = root / "permute27-comparison-capture-error.json"
    failure = decode(whole(failure_path)[0]) if failure_path.exists() else None
    if name in capture_refusals:
        need(failure is not None
             and failure["status"] == "PERMUTE_PROJECTED_COMPARISON_CAPTURE_FAILED"
             and failure["complete_traceback"]
             and failure["original_gate_changed"] is False,
             "complete actual capture failure persisted without gate override")
    else:
        need(failure is None, "valid54 capture completed without failure")
    parsed = None
    parse_primary = None
    transported = console
    if name in NAMES[11:]:
        transported = damaged_console(console, name)
        write(directory / "complete-damaged-console.txt", transported.encode("utf-8"))
    try:
        payload_raw, payload, part_count = decode_transport(transported)
        payload_path = root / "permute27-projected-comparisons" / "complete-projected-comparisons.json"
        need(whole(payload_path)[0] == payload_raw, "transport equals complete actual saved file")
        expected = [{key: row[key] for key in FIELDS} for row in checks]
        need(payload["complete_projected_checks"] == expected
             and payload["comparison_count"] == 54
             and payload["original_report_status"] == report["status"]
             and payload["original_primary_present"] == report["primary_present"]
             and payload["original_complete_primary"] == report.get("complete_primary")
             and payload["complete_population"] == population
             and payload["complete_declaration_pins"] == pins
             and payload["no_inner_projected_field_filtered"] is True,
             "all six original fields of every54 record and full original metadata retained")
        need(payload["complete_comparison_envelope"] ==
             {key: value for key, value in comparison.items() if key != "complete_checks"},
             "complete existing comparison envelope preserved")
        need(whole(payload_path.parent / "complete-capture-source.py")[0] == module_raw,
             "entire exact executed capture source preserved")
        parsed = dict(complete_identity=identity(payload_raw), part_count=part_count,
                      comparison_count=len(payload["complete_projected_checks"]))
    except BaseException as error:
        parse_primary = dict(type_module=type(error).__module__,
            type_name=type(error).__qualname__, message=str(error),
            complete_traceback=traceback.format_exc())
    expected_transport_refusal = name in capture_refusals or name in NAMES[11:]
    need((parse_primary is not None) == expected_transport_refusal,
         "actual complete transport acceptance or exact refusal")
    if name in NAMES[:3]:
        need(parsed is not None and parsed["part_count"] >= 2,
             "whole multipart54 positive transport")
    result = dict(name=name, ordinal=ordinal, status="PASS",
        fixture_report=input_fact, complete_console=console_fact,
        actual_capture_failure=failure, actual_transport_result=parsed,
        complete_transport_primary=parse_primary,
        original_guard_before=before_guard, original_guard_after=after_guard,
        complete_report_unchanged=True, original_gate_unchanged=True,
        actual_source_file_IO=True, actual_CPython=True,
        actual_native=False, actual_Torch=False)
    write(directory / "complete-case-result.json", encode(result))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    base = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_symlink(),
         "fresh canonical controls output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.permute.complete-projected-retention-source-controls.v1",
        status="FAIL", control_count=0, expected_control_count=14, cases=[],
        input_pin=INPUT_PIN, complete_primary=None, actual_CPython=True,
        actual_SOURCE_file_IO=True, actual_native=False, actual_Torch=False,
        numeric_qualification=False)
    try:
        fixed_raw = source(base, INPUT_PIN)
        fixed = decode(fixed_raw)
        need(fixed["schema"] == "heptatorch.permute.complete-projected-retention-controls-input.v1"
             and fixed["case_names"] == list(NAMES), "entire fixed14 SOURCE population")
        raws = {role: source(base, pin) for role, pin in fixed["sources"].items()}
        report["complete_read_sources"] = fixed["sources"]
        before = raws["workflow_before"]
        after = raws["workflow_after"]
        component = decode(raws["component"])
        need(component["workflow"]["complete_before_UTF8"].encode("utf-8") == before
             and component["workflow"]["complete_after_UTF8"].encode("utf-8") == after
             and component["new_module"]["complete_UTF8"].encode("utf-8") == raws["module"]
             and component["actual_CPython"] is False
             and component["actual_native"] is False, "complete fixed production source derivation")
        edits = component["workflow"]["exact_edits"]
        need(len(edits) == 1 and edits[0]["kind"] == "insert", "one additive capture edit")
        edit = edits[0]
        position = edit["offset_bytes"]
        insertion = edit["complete_inserted_UTF8"].encode("utf-8")
        need(after[:position] + after[position + len(insertion):] == before
             and after[position:position + len(insertion)] == insertion,
             "entire actual workflow inverse preserves every old byte")
        old_tree = ast.parse(snippet(before), "<fixed-original-PERMUTE_ACTUAL>")
        new_tree = ast.parse(snippet(after), "<fixed-candidate-PERMUTE_ACTUAL>")
        functions = [one(old_tree, lambda n, name=name: isinstance(n, ast.FunctionDef)
                         and n.name == name, "one actual " + name) for name in ("need", "whole")]
        for function in functions:
            other = one(new_tree, lambda n: isinstance(n, ast.FunctionDef)
                        and n.name == function.name, "one unchanged actual " + function.name)
            need(ast.dump(function, include_attributes=False) ==
                 ast.dump(other, include_attributes=False), "complete original function AST unchanged")
        guard_label = "actual complete supervisor returned an observed match without primary failure"
        def is_guard(node):
            return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                    and isinstance(node.value.func, ast.Name) and node.value.func.id == "need"
                    and len(node.value.args) == 2 and isinstance(node.value.args[1], ast.Constant)
                    and node.value.args[1].value == guard_label)
        guard = one(old_tree, is_guard, "one actual original MATCH predicate")
        candidate_guard = one(new_tree, is_guard, "one actual unchanged MATCH predicate")
        need(ast.dump(guard, include_attributes=False) ==
             ast.dump(candidate_guard, include_attributes=False), "entire old MATCH guard unchanged")
        capture = one(new_tree, lambda n: isinstance(n, ast.Try)
                      and any(h.name == "_retention_error" for h in n.handlers),
                      "one actual catch-and-retain workflow block")
        pins_node = one(old_tree, lambda n: isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == "PINS" for t in n.targets),
                        "one complete original declaration pins assignment")
        pins_space = dict(json=json)
        exec(compile_nodes([pins_node], "<actual-workflow-complete-PINS>"), pins_space)
        pins = pins_space["PINS"]
        diagnostic = decode(raws["diagnostic"])
        population = decode(raws["population"])
        need(pins["diagnostic"] == fixed["diagnostic_canonical"]
             and pins["public"] == diagnostic["public_installation_contract"]
             and pins["scalar"] == diagnostic["parent_scalar_execution"],
             "all original workflow PINS equal complete current production declarations")
        need(component["new_module"]["canonical"] == fixed["module_production"],
             "exact actual new module canonical pin")
        for ordinal, name in enumerate(NAMES):
            report["cases"].append(case(name, ordinal, output, raws["module"],
                fixed["module_production"], pins, diagnostic, population, functions, guard, capture))
        report["control_count"] = len(report["cases"])
        need(report["control_count"] == 14
             and [row["name"] for row in report["cases"]] == list(NAMES)
             and all(row["status"] == "PASS" for row in report["cases"]),
             "all14 actual SOURCE controls completed")
        report["status"] = "PASS_COMPLETE_PROJECTED_RETENTION_SOURCE_CONTROLS"
    except BaseException as error:
        report["complete_primary"] = dict(type_module=type(error).__module__,
            type_name=type(error).__qualname__, message=str(error),
            complete_traceback=traceback.format_exc())
    finally:
        report["control_count"] = len(report["cases"])
        report["complete_result_file"] = str(output / "complete-source-controls.json")
        fact = write(output / "complete-source-controls.json", encode(report))
        print(json.dumps(dict(status=report["status"], control_count=report["control_count"],
            complete_report_identity={key: fact[key] for key in ("bytes", "sha256", "blob_sha")},
            actual_native=False, actual_Torch=False), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_PROJECTED_RETENTION_SOURCE_CONTROLS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

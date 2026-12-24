#!/usr/bin/env python3
"""Execute the fixed Owner True CLI, actual False API, and independent complete readback."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/source-workflow-v1/"
MAX_INPUT = 1 << 20
MAX_OUTPUT = 1 << 24
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
SOURCE_STATUS = "PASS_ACTUAL_FLOAT32_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
GRAPH_STATUS = "PASS_COMPLETE_FLOAT32_OWNER_SOURCE_GRAPH_READBACK_ONLY"


def need(ok, label):
    if not ok:
        raise ValueError(label)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}


def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right


def decode(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            need(k not in out, "unique complete JSON keys")
            out[k] = v
        return out
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(st):
    return {k: getattr(st, k) for k in ("st_dev", "st_ino", "st_mode", "st_nlink",
                                       "st_size", "st_mtime_ns", "st_ctime_ns")}


def canonical(path, exists=True):
    path = Path(path).absolute()
    need(path == path.resolve(strict=exists), "canonical complete physical path")
    for parent in (path, *path.parents):
        need(not parent.is_symlink(), "no symlink in complete physical path")
    return path


def read_complete(path, cap=MAX_OUTPUT):
    path = canonical(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        a = os.fstat(stream.fileno())
        need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and 0 <= a.st_size <= cap,
             "bounded ordinary unlinked-alias-free complete file")
        raw = stream.read(cap + 1)
        need(stream.read(1) == b"" and len(raw) == a.st_size, "whole file EOF")
        b = os.fstat(stream.fileno())
    need(physical(a) == physical(b) == physical(path.stat()), "stable complete physical read")
    return raw, dict(path=str(path), identity=identity(raw), physical=physical(a))


def under(root, relative):
    need(type(relative) is str and relative and "\\" not in relative,
         "relative fixed path")
    parts = Path(relative).parts
    need(not Path(relative).is_absolute() and Path(relative).as_posix() == relative
         and all(p not in ("", ".", "..") for p in parts), "normalized fixed path")
    return canonical(root / relative)


def fixed(root, pin):
    need(type(pin) is dict and set(pin) == PIN_FIELDS and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= MAX_INPUT, "exact four-field fixed input")
    raw, fact = read_complete(under(root, pin["path"]), MAX_INPUT)
    need(identity(raw) == wanted(pin), "whole fixed input three identities")
    return raw, fact


def write_raw(path, raw):
    need(type(raw) is bytes and len(raw) <= MAX_OUTPUT, "bounded complete original output")
    path = canonical(path, exists=False)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = read_complete(path)
    need(saved == raw, "complete output bytes readback")
    return fact


def save(path, value):
    raw = encode(value)
    need(same(decode(raw), value), "wrapper report uses JSON native values")
    return write_raw(path, raw)


def load_module(root, pin, name):
    raw, unused = fixed(root, pin)
    module = types.ModuleType(name)
    module.__file__ = str(under(root, pin["path"]))
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def load_bundle(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
         and __debug__, "actual CPython3.12 -I -S -B")
    root = canonical(args.repository)
    need(root.is_dir() and Path.cwd() == root, "actual checkout root and cwd")
    input_path = under(root, args.input)
    raw, input_fact = read_complete(input_path, MAX_INPUT)
    need(identity(raw)["sha256"] == args.input_sha256, "exact complete wrapper input SHA256")
    I = decode(raw)
    need(I["schema"] == "heptatorch.float32-owner.two-mode-source-workflow-input.v1"
         and I["prefix"] == PREFIX and I["full_source_controls"] == [106, 76, 10, 10, 138, 3]
         and I["modes"] == [True, False] and I["native_qualification_granted"] is False,
         "fixed SOURCE-only two-mode contract")
    seen, rows = {}, []
    compiled = 0
    for p in I["files"]:
        need(p["path"] not in seen, "unique whole wrapper input")
        body, fact = fixed(root, p)
        seen[p["path"]] = p
        rows.append(dict(pin=p, fact=fact))
        if p["path"].endswith(".py"):
            compile(body, str(under(root, p["path"])), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    need(len(rows) == I["file_count"] and compiled == I["Python_count"]
         and sum(p["bytes"] for p in I["files"]) == I["complete_bytes"],
         "all complete input and Python body counts")
    need(seen[I["programs"]["runner"]["path"]] == I["programs"]["runner"]
         and canonical(__file__) == under(root, I["programs"]["runner"]["path"]),
         "actual fixed wrapper program")
    original = decode(fixed(root, I["source_input"])[0])
    need(original["program"] == I["source_program"] and len(original["files"]) == 131
         and original["files"] == I["files"][:131]
         and all(seen[p["path"]] == p for p in original["files"]),
         "entire ordered131 source input prefix")
    return root, I, input_fact, rows


def snapshot(root):
    root = canonical(root)
    rows, dirs = [], []
    for current, directory_names, names in os.walk(root, followlinks=False):
        directory_names.sort()
        names.sort()
        current = canonical(current)
        for name in directory_names:
            path = canonical(current / name)
            need(path.is_dir(), "complete ordinary source output directory")
            dirs.append(str(path.relative_to(root)))
        for name in names:
            path = current / name
            raw, fact = read_complete(path)
            rows.append(dict(relative=path.relative_to(root).as_posix(), fact=fact))
    return dict(root=str(root), directories=dirs, files=rows)


def source_flags(report):
    need(report["actual_CPython"] is True and report["actual_HIA_compiler"] is False
         and report["actual_native"] is False and report["actual_Torch"] is False
         and report["native_qualification_granted"] is False
         and report["full_PyTorch_qualification"] is False
         and report["primary_present"] is False and report["complete_retention_errors"] == [],
         "complete successful SOURCE-only flags")


def check_source_report(root, I, report, mode):
    source_flags(report)
    need(type(mode) is bool and report["status"] == (SOURCE_STATUS if mode else GRAPH_STATUS)
         and report["controls_requested"] is mode
         and report["full_current_SOURCE_controls_completed"] is mode
         and report["original106_and76_and10_and10_controls_reexecuted"] is mode
         and report["actual_HIA_source_control_flow_interpreted"] is mode,
         "full versus graph-only report is explicit")
    source = decode(fixed(root, I["source_input"])[0])
    need(report["source_input"] == I["source_input"]
         and report["component"] == source["fixed"]["component"]
         and report["candidate_owner"] == source["fixed"]["candidate_owner"]
         and report["parent_owner"] == report["predecessor_candidate_owner"] == source["fixed"]["predecessor_owner"],
         "exact source and Owner roles")
    need(report["complete_source_input_count"] == 131
         and report["compiled_python_input_count"] == 19
         and len(report["compiled_python_inputs"]) == 19
         and report["complete_defined_functions"] == 4047
         and report["complete_exported_functions"] == 4030
         and report["unchanged_units"] == 63 and len(report["complete_unit_routes"]) == 64,
         "both actual131/19 full64 graph populations")
    declared = {p["path"]: p for p in source["files"]}
    need(len(report["complete_source_inputs"]) == len(declared), "all131 actual input facts")
    for row in report["complete_source_inputs"]:
        need(declared.get(row["pin"]["path"]) == row["pin"], "every actual SOURCE input is declared")
        raw, fact = fixed(root, row["pin"])
        need(all(fact["physical"][k] == v for k, v in row["physical"].items()),
             "actual source producer physical input remains unchanged")
    need({r["pin"]["path"] for r in report["complete_source_inputs"]} == set(declared),
         "no missing complete SOURCE input")
    need(report["global_source_counts"] == dict(all_calls=45478, external_calls=31889,
         strict_limit=32768, actual_ELF_rows_received=False)
         and report["probe_source_counts"] == dict(all_calls=45486, external_calls=31896,
         strict_limit=32768, actual_ELF_rows_received=False),
         "complete main and original probe call bounds")
    need(report["arithmetic_core_aggregate_changed"] is False
         and report["C11_execution_bridge_changed"] is False
         and report["original_Bool_I64_F64_domains_unchanged"] is True
         and report["all_original_pointer_length_live_full_bytes_predicates_unchanged"] is True
         and report["native_failure_case_reexecuted"] is False,
         "no false native or arithmetic change claim")
    old = report["complete_original_SOURCE_report"]
    source_flags(old)
    expected = [106, 76, 10, 10] if mode else [0, 0, 0, 0]
    fields = ["source_classifier_control_count", "predecessor_source_classifier_control_count",
              "portable_rejection_control_count", "original_plan_pin_boundary_control_count"]
    arrays = ["complete_classifier_source_controls", "complete_predecessor_classifier_source_controls",
              "complete_portable_rejections", "complete_original_plan_pin_boundary_controls"]
    need([old[k] for k in fields] == expected
         and [len(old[k]) for k in arrays] == expected
         and old["source_classifier_positive_count"] == (15 if mode else 0)
         and old["source_classifier_fallback_count"] == (91 if mode else 0)
         and old["complete_source_input_count"] == 115,
         "all complete original106/76/10/10 results or explicit zero mode")
    need(report["current_source_classifier_control_count"] == (138 if mode else 0)
         and len(report["complete_classifier_source_controls"]) == (138 if mode else 0)
         and report["current_source_classifier_positive_count"] == (27 if mode else 0)
         and report["current_source_classifier_fallback_count"] == (111 if mode else 0)
         and report["portable_rejection_control_count"] == (3 if mode else 0)
         and len(report["complete_portable_rejections"]) == (3 if mode else 0),
         "all complete current138/3 results or explicit zero mode")
    return dict(mode=mode, status=report["status"], complete_original_counts=expected,
                complete_current_counts=[138, 3] if mode else [0, 0],
                complete_fields=20, complete_units=64, source_inputs=131, Python_inputs=19)


def complete_mode_outputs(I, mode_root, report):
    mode_root = canonical(mode_root)
    expected_current = I["current_supplements"]
    need(set(report["complete_saved_outputs"]) == set(expected_current), "all eight current output bodies")
    current = {}
    for name in expected_current:
        pin = report["complete_saved_outputs"][name]
        path = mode_root / name
        raw, fact = read_complete(path)
        need(pin["path"] == str(path) and identity(raw) == wanted(pin), "whole current supplementary original")
        value = decode(raw)
        current[name] = dict(fact=fact, value=value)
    old_dir = mode_root / "predecessor-source"
    old = report["complete_original_SOURCE_report"]
    need(set(old["complete_saved_outputs"]) == set(I["previous_supplements"]), "all six original output bodies")
    previous = {}
    for name in I["previous_supplements"]:
        pin = old["complete_saved_outputs"][name]
        raw, fact = read_complete(old_dir / name)
        need(pin["path"] == name and identity(raw) == wanted(pin), "whole previous supplementary original")
        previous[name] = dict(fact=fact, value=decode(raw))
    old_raw, old_fact = read_complete(old_dir / "source-report.json")
    old_pin = report["complete_original_SOURCE_report_file"]
    need(old_pin["path"] == str(old_dir / "source-report.json")
         and identity(old_raw) == wanted(old_pin) and same(decode(old_raw), old),
         "complete saved predecessor report equals entire embedded report")
    for name, fields in (("main-graph.json", (4047, 4030, 45478, 31889)),
                         ("probe-graph.json", (4048, 4031, 45486, 31896))):
        for graph in (current[name]["value"], previous[name]["value"]):
            need(graph["total_native_defined_functions"] == fields[0]
                 and graph["global_exports"] == fields[1]
                 and graph["source_call_prediction"] == dict(all_calls=fields[2], external_calls=fields[3],
                      strict_limit=32768, actual_ELF_rows_received=False), "whole ABI/DAG/probe graph counts")
    structures = current["structure-SSA.json"]["value"]
    typed = current["typed-calls.json"]["value"]
    need(len(structures) == len(typed) == 4047
         and all(type(r["highest_slot"]) is int and r["highest_slot"] <= 2047 for r in structures)
         and sum(r["calls"] for r in typed) == 45478,
         "entire original structural SSA and typed-call bodies")
    need(identity(encode(structures)) == report["complete_structure_SSA"]
         and identity(encode(typed)) == report["complete_typed_calls"],
         "complete report structural and typed-call identities")
    tree = snapshot(mode_root)
    expected_paths = set(expected_current) | {"source-report.json", "predecessor-source/source-report.json"}
    expected_paths |= {"predecessor-source/" + name for name in I["previous_supplements"]}
    need({row["relative"] for row in tree["files"]} == expected_paths and len(tree["files"]) == 16,
         "entire exact sixteen-file original mode tree")
    return dict(current={k: v["fact"] for k, v in current.items()},
                previous={k: v["fact"] for k, v in previous.items()},
                predecessor_report=old_fact, complete_output_tree=tree)


def full_gate(root, I):
    raw, unused = fixed(root, I["programs"]["full_source_gate_parent"])
    parsed = ast.parse(raw, filename=str(under(root, I["programs"]["full_source_gate_parent"]["path"])))
    selected = []
    lines = raw.splitlines(keepends=True)
    for name in ("need", "require_full_current_owner_source"):
        nodes = [n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(nodes) == 1 and not nodes[0].decorator_list, "one complete unmodified original gate definition")
        node = nodes[0]
        segment = b"".join(lines[node.lineno - 1:node.end_lineno])
        need(identity(segment) == I["full_gate_regions"][name], "full original gate function bytes")
        selected.append(node)
    module = types.ModuleType("complete_original_float32_SOURCE_gate")
    module.__file__ = str(under(root, I["programs"]["full_source_gate_parent"]["path"]))
    exec(compile(ast.Module(body=selected, type_ignores=[]), module.__file__, "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    return module.require_full_current_owner_source


def inspect_process(directory, command, seconds, require_success=True):
    directory = canonical(directory)
    raw, receipt_fact = read_complete(directory / "runner.json", MAX_INPUT)
    receipt = decode(raw)
    need(receipt["argv"] == command and receipt["timeout_seconds"] == seconds
         and receipt["started"] is True and type(receipt["pid"]) is int
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out", False)
         and "execution_error" not in receipt and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == [],
         "full original supervised process stopped without unresolved cleanup")
    streams = {}
    for name in ("stdout", "stderr"):
        body, fact = read_complete(directory / ("runner." + name))
        need(len(body) == receipt[name + "_bytes"]
             and identity(body)["sha256"] == receipt[name + "_sha256"],
             "complete original stopped stream identity")
        streams[name] = fact
    need(type(receipt["exit_code"]) is int, "original stopped integer exit status")
    if require_success:
        need(receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0,
             "successful source child has exit zero and empty stderr")
    return dict(receipt=receipt, receipt_file=receipt_fact, complete_streams=streams)


def expected_commands(root, I, args, evidence):
    python = str(canonical(sys.executable))
    common = ["--repository", str(root), "--input", args.input,
              "--input-sha256", args.input_sha256]
    runner = str(under(root, I["programs"]["runner"]["path"]))
    return {
        "full": [python, "-I", "-S", "-B", str(under(root, I["source_program"]["path"])),
                 "--repository", str(root), "--input", I["source_input"]["path"],
                 "--input-sha256", I["source_input"]["sha256"], "--output", str(evidence / "full-mode")],
        "graph": [python, "-I", "-S", "-B", runner, "graph", *common,
                  "--output", str(evidence / "graph-mode")],
        "readback": [python, "-I", "-S", "-B", runner, "readback", *common,
                     "--output", str(evidence / "readback"), "--evidence", str(evidence)]
    }


def graph_mode(root, I, args):
    output = canonical(args.output, exists=False)
    need(not output.exists() and root not in output.parents, "fresh external graph-only output")
    output.mkdir()
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.actual-source-admission.v1",
                  status="FAIL", primary_present=False, actual_CPython=True, actual_HIA_compiler=False,
                  actual_native=False, actual_Torch=False, native_qualification_granted=False,
                  full_PyTorch_qualification=False, complete_retention_errors=[])
    original = load_module(root, I["source_program"], "actual_fixed_float32_source_graph")
    source = decode(fixed(root, I["source_input"])[0])
    declared = {p["path"]: p for p in source["files"]}
    bound, counts = {}, {}
    def external(pin):
        need(type(pin) is dict and declared.get(pin["path"]) == pin, "actual graph caller complete external custody")
        body, fact = fixed(root, pin)
        need(pin["path"] not in bound or same(bound[pin["path"]], fact),
             "actual external graph caller observes unchanged complete physical input")
        bound[pin["path"]] = fact
        counts[pin["path"]] = counts.get(pin["path"], 0) + 1
        return body
    primary = None
    try:
        report = original.verify(root, I["source_input"], external_bind=external,
                                 controls=False, output=output)
        check_source_report(root, I, report, False)
        need(set(bound) == set(declared), "graph-only real caller read every one of131 fixed sources")
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            # The unchanged original writer defines the report boundary; do not compare
            # an arbitrary returned Python container with JSON-decoded output.
            raw = original.encode(report)
            fact = write_raw(output / "source-report.json", raw)
            save(output.parent / "graph-only-call.json",
                 dict(schema="heptatorch.float32-owner.actual-False-call.v1",
                      status="PASS" if primary is None else "FAIL", controls_argument=False,
                      actual_fixed_verify_called=True, external_custody_actual=True,
                      complete_report=fact, complete_external_inputs=bound,
                      actual_external_read_counts=counts, actual_CPython=True,
                      actual_native=False, native_qualification_granted=False))
            print(json.dumps(dict(status=report["status"], source_report=identity(raw),
                                  primary_present=report["primary_present"], actual_CPython=True,
                                  actual_HIA_compiler=False, actual_native=False, actual_Torch=False),
                             sort_keys=True), flush=True)
        except BaseException as retention:
            if primary is not None:
                primary.add_note("complete graph-only retention failed: " + repr(retention))
            else:
                raise


def readback_mode(root, I, args):
    output = canonical(args.output, exists=False)
    evidence = canonical(args.evidence)
    need(not output.exists() and root not in output.parents and output.parent == evidence,
         "fresh external complete reader output")
    output.mkdir()
    report = dict(schema="heptatorch.float32-owner.complete-two-mode-readback.v1",
                  status="FAIL", actual_CPython=True, actual_native=False, native_qualification_granted=False,
                  primary_present=False, complete_retention_errors=[])
    primary = None
    try:
        commands = expected_commands(root, I, args, evidence)
        modes, input_rows = {}, {}
        for role, mode in (("full", True), ("graph", False)):
            process = inspect_process(evidence / (role + "-process"), commands[role], I["mode_seconds"])
            raw, fact = read_complete(evidence / (role + "-mode") / "source-report.json")
            value = decode(raw)
            checked = check_source_report(root, I, value, mode)
            outputs = complete_mode_outputs(I, evidence / (role + "-mode"), value)
            stdout_raw = read_complete(evidence / (role + "-process") / "runner.stdout")[0]
            stdout = decode(stdout_raw)
            need(stdout["status"] == value["status"] and stdout["source_report"] == identity(raw)
                 and stdout["primary_present"] is False, "actual original child summary binds complete report")
            modes[role] = dict(checked=checked, report=fact, complete_saved_outputs=outputs,
                               original_process=process)
            input_rows[role] = value
        true, false = input_rows["full"], input_rows["graph"]
        contract = decode(fixed(root, I["caller_contract"])[0])
        names = [row["field"] for row in contract["all_twenty_actual_owner_return_fields"]]
        need(names == I["caller_fields"] and len(names) == len(set(names)) == 20,
             "all20 complete actual caller fields")
        relations = []
        for field in names:
            need(field in true and field in false, "both modes preserve actual caller field " + field)
            if field == "status":
                need(true[field] == SOURCE_STATUS and false[field] == GRAPH_STATUS,
                     "status distinguishes complete controls from graph-only readback")
            else:
                need(same(true[field], false[field]), "whole actual caller field survives graph-only mode: " + field)
            relations.append(dict(field=field, complete_full_value=true[field],
                                  complete_graph_value=false[field], values_equal=field != "status"))
        gate = full_gate(root, I)
        fixture = dict(owner_source_input=I["source_input"], owner_component=true["component"])
        need(gate(true, fixture) is None, "complete original full SOURCE gate accepts actual True report")
        refusal = None
        try:
            gate(false, fixture)
        except ValueError as error:
            refusal = dict(type=type(error).__name__, message=str(error))
        need(refusal == dict(type="ValueError", message=I["full_gate_refusal"]),
             "the same original full SOURCE gate actually refuses untouched False report")
        call_raw, call_fact = read_complete(evidence / "graph-only-call.json")
        call = decode(call_raw)
        need(call["status"] == "PASS" and call["controls_argument"] is False
             and call["actual_fixed_verify_called"] is True and call["external_custody_actual"] is True
             and same(call["complete_report"], modes["graph"]["report"])
             and len(call["complete_external_inputs"]) == 131
             and set(call["complete_external_inputs"]) == set(call["actual_external_read_counts"])
             and all(type(n) is int and n > 0 for n in call["actual_external_read_counts"].values()),
             "actual False call and complete external custody retained")
        report.update(status="PASS_ACTUAL_TRUE_AND_FALSE_SOURCE_READBACK_ONLY",
                      modes=modes, complete_twenty_caller_relations=relations,
                      full_source_gate=dict(parent=I["programs"]["full_source_gate_parent"],
                                            regions=I["full_gate_regions"], actual_True_accepted=True,
                                            actual_untouched_False_refused=refusal),
                      complete_actual_False_call=call_fact,
                      complete_old_controls=[106, 76, 10, 10], complete_new_controls=[138, 3],
                      graph_mode_controls=[0, 0, 0, 0, 0, 0],
                      graph_only_may_satisfy_full_SOURCE=False,
                      actual_HIA_compiler=False, actual_Torch=False, full_PyTorch_qualification=False)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            fact = save(output / "report.json", report)
            print(json.dumps(dict(status=report["status"], report=fact["identity"],
                                  primary_present=report["primary_present"], actual_native=False),
                             sort_keys=True), flush=True)
        except BaseException as retention:
            if primary is not None:
                primary.add_note("complete independent readback retention failed: " + repr(retention))
            else:
                raise


def run_mode(root, I, args, input_fact, initial_rows):
    output = canonical(args.output, exists=False)
    need(not output.exists() and root not in output.parents, "fresh external SOURCE workflow output")
    output.mkdir()
    context = {k: os.environ[k] for k in I["public_parent_context_fields"]}
    need(context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and context["GITHUB_JOB"] == "source" and context["GITHUB_WORKFLOW"] == I["workflow_name"]
         and re.fullmatch(r"[0-9a-f]{40}", context["GITHUB_SHA"]) is not None,
         "actual authorized repository, job and current commit")
    head = (root / ".git" / "HEAD").read_bytes()
    need(head == (context["GITHUB_SHA"] + "\n").encode("ascii"), "actual detached checkout at current commit")
    supervisor = load_module(root, I["programs"]["supervisor"], "unchanged_original_SOURCE_supervisor")
    commands = expected_commands(root, I, args, output)
    report = dict(schema="heptatorch.float32-owner.supervised-two-mode-source.v1", status="FAIL",
                  context=context, wrapper_input=input_fact, complete_initial_inputs=initial_rows,
                  actual_CPython=True, actual_HIA_compiler=False, actual_native=False, actual_Torch=False,
                  native_qualification_granted=False, full_PyTorch_qualification=False,
                  primary_present=False, complete_failures=[], complete_retention_errors=[], processes=[])
    primary = None
    try:
        for role in ("full", "graph", "readback"):
            process_dir = output / (role + "-process")
            process_dir.mkdir()
            seconds = I["readback_seconds"] if role == "readback" else I["mode_seconds"]
            try:
                receipt = supervisor.execute(commands[role], process_dir, seconds,
                                             cwd=root, mirror_stderr=False)
                stopped = inspect_process(process_dir, commands[role], seconds, require_success=False)
                need(same(receipt, stopped["receipt"]), "full saved original supervisor receipt equals returned result")
                report["processes"].append(dict(role=role, original_process=stopped))
                if receipt["exit_code"] != 0 or receipt["stderr_bytes"] != 0:
                    report["complete_failures"].append(dict(role=role, error="actual child failed",
                        exit_code=receipt["exit_code"], complete_stdout=stopped["complete_streams"]["stdout"],
                        complete_stderr=stopped["complete_streams"]["stderr"]))
            except BaseException:
                report["complete_failures"].append(dict(role=role, complete_failure=traceback.format_exc()))
                # No subsequent process may start until the original complete tree is known stopped.
                inspect_process(process_dir, commands[role], seconds, require_success=False)
        rows_after = []
        for before in initial_rows:
            raw, fact = fixed(root, before["pin"])
            need(same(fact, before["fact"]), "all fixed wrapper inputs remain unchanged after all actual children")
            rows_after.append(dict(pin=before["pin"], fact=fact))
        report["complete_final_inputs"] = rows_after
        final_input_raw, final_input_fact = read_complete(under(root, args.input), MAX_INPUT)
        need(same(final_input_fact, input_fact), "complete wrapper input physical identity unchanged")
        report["wrapper_input_after"] = final_input_fact
        need(not report["complete_failures"], "one or more actual SOURCE or complete reader children failed")
        reader_raw, reader_fact = read_complete(output / "readback" / "report.json")
        reader = decode(reader_raw)
        need(reader["status"] == "PASS_ACTUAL_TRUE_AND_FALSE_SOURCE_READBACK_ONLY"
             and reader["primary_present"] is False and reader["complete_retention_errors"] == []
             and reader["graph_only_may_satisfy_full_SOURCE"] is False,
             "independent complete reader must actually succeed")
        report.update(status="PASS_ACTUAL_COMPLETE_FLOAT32_OWNER_TWO_MODE_SOURCE_ONLY",
                      complete_independent_readback=reader_fact, all_twenty_caller_fields_retained=True,
                      original_202_and_current141_controls_complete=True,
                      actual_controls_False_graph_only_rejected_by_full_gate=True)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            save(output / "complete-failure.json",
                 dict(schema="heptatorch.float32-owner.complete-source-failure.v1",
                      primary_present=report["primary_present"], status=report["status"],
                      complete_failure=report.get("complete_failure"),
                      complete_child_failures=report["complete_failures"],
                      complete_retention_errors=report["complete_retention_errors"],
                      actual_native=False, native_qualification_granted=False))
            fact = save(output / "report.json", report)
            print(json.dumps(dict(status=report["status"], report=fact["identity"],
                                  primary_present=report["primary_present"], actual_native=False),
                             sort_keys=True), flush=True)
        except BaseException as retention:
            if primary is not None:
                primary.add_note("complete workflow SOURCE retention failed: " + repr(retention))
            else:
                raise


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("mode", choices=("run", "graph", "readback"))
    p.add_argument("--repository", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--input-sha256", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--evidence")
    args = p.parse_args()
    root, I, input_fact, rows = load_bundle(args)
    if args.mode == "run":
        run_mode(root, I, args, input_fact, rows)
    elif args.mode == "graph":
        graph_mode(root, I, args)
    else:
        need(args.evidence is not None, "complete reader evidence directory")
        readback_mode(root, I, args)


if __name__ == "__main__":
    main()

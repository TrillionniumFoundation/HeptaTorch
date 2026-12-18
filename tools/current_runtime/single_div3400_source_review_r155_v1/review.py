#!/usr/bin/env python3
"""Independent data-only review of the exact 3399 -> 3400 HIA change.

The finite evaluator interprets source control flow and symbolic call ordering.
It does not load an ELF, call Torch, or validate floating point values, allocation,
Owner memory, descriptor premises, or all possible runtime states.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys

PARENT = (11141987, "41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c")
ACTUAL = (11152676, "fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4")
EDITS = (16034, "873368cee97c8f33d08117abcf5a5093868d45838972cfc7443f067fcd79470a")
MASK = (1 << 64) - 1
FN = re.compile(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", re.M | re.S)
BLOCK = re.compile(r"^block ([A-Za-z0-9_]+)\(([^\n]*)\)\n(.*?)(?=^block |^end\n)", re.M | re.S)
INS = re.compile(r"  ([A-Za-z0-9_]+):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$")
EDGE = re.compile(r"([A-Za-z0-9_]+)\(([^)]*)\)")

def need(ok, why):
    if not ok:
        raise AssertionError(why)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected=None):
    raw = Path(path).read_bytes()
    if expected:
        need((len(raw), hashlib.sha256(raw).hexdigest()) == expected, "whole input identity: " + str(path))
    return raw

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()

def functions(source):
    rows = list(FN.finditer(source))
    names = [m.group(1) for m in rows]
    need(len(names) == len(set(names)), "unique complete functions")
    need(source.count("\nfn ") + int(source.startswith("fn ")) == len(names), "all function declarations")
    return names, {m.group(1): m.group(0) for m in rows}

class Program:
    def __init__(self, source):
        self.entry = re.search(r" entry\(([^)]+)\)\n", source).group(1)
        self.blocks = {}
        for m in BLOCK.finditer(source):
            params = [v.split(":")[0] for v in m.group(2).split(",") if v]
            lines = [v for v in m.group(3).splitlines() if v]
            self.blocks[m.group(1)] = (params, lines)
        need(self.entry in self.blocks, "entry exists")

    def run(self, model, arguments, start=None, stop=()):
        label = self.entry if start is None else start
        values = list(arguments)
        visits = []
        for _ in range(4096):
            need(label in self.blocks, "known block: " + label)
            params, lines = self.blocks[label]
            need(len(params) == len(values), "edge arity at " + label)
            if label in stop:
                return dict(stopped=label, arguments=values, visits=visits)
            env = dict(zip(params, values))
            visits.append(label)
            for line in lines:
                m = INS.fullmatch(line)
                if m:
                    dest, typ, op, argtext, metadata = m.groups()
                    args = [env[x] for x in argtext.split(",") if x]
                    meta = {} if metadata is None else json.loads(metadata)
                    if op == "const":
                        value = meta["value"]
                    elif op == "call":
                        value = model.call(meta["function"], args)
                    elif op.startswith("compare."):
                        a, b = args
                        value = {"eq": a == b, "ne": a != b, "lt": a < b,
                                 "le": a <= b, "gt": a > b, "ge": a >= b}[op[8:]]
                    elif op == "bool.and":
                        value = bool(args[0] and args[1])
                    elif op == "bool.or":
                        value = bool(args[0] or args[1])
                    elif op == "bool.not":
                        value = not args[0]
                    elif op == "bit.or":
                        value = args[0] | args[1]
                    elif op == "int.add.wrap":
                        value = (args[0] + args[1]) & MASK
                    elif op == "int.mul.wrap":
                        value = (args[0] * args[1]) & MASK
                    elif op == "int.sub.wrap":
                        value = (args[0] - args[1]) & MASK
                    elif op == "select":
                        value = args[1] if args[0] else args[2]
                    else:
                        raise AssertionError("unsupported source operation: " + op)
                    need(typ in ("u64", "bool"), "only reviewed finite integer/control types")
                    env[dest] = value
                    continue
                text = line.strip()
                if text.startswith("ret("):
                    names = text[4:-1].split(",")
                    need(len(names) == 1, "one return")
                    return dict(returned=env[names[0]], visits=visits)
                if text.startswith("jump "):
                    edge = EDGE.fullmatch(text[5:])
                elif text.startswith("branch "):
                    rest = text[7:]
                    condition, rest = rest.split(" ", 1)
                    edges = list(EDGE.finditer(rest))
                    need(len(edges) == 2 and rest == edges[0].group(0) + " " + edges[1].group(0), "two exact edges")
                    edge = edges[0 if env[condition] else 1]
                else:
                    raise AssertionError("unsupported statement: " + line)
                need(edge is not None, "complete edge")
                label, argtext = edge.groups()
                values = [env[x] for x in argtext.split(",") if x]
                break
            else:
                raise AssertionError("unterminated block")
        raise AssertionError("finite source evaluator budget")

class Model:
    def __init__(self, programs, left_flag=1, right_flag=1, operation=4, caches=None, shared=False):
        self.programs = programs
        self.left, self.right, self.node, self.seed = 1, 1 if shared else 2, 3, 4
        need(not shared or left_flag == right_flag, "one shared parent has one actual flag")
        self.memory = {0: 0}
        for node in (1, 2, 3, 4):
            self.memory.update({node * 4096 + i: 0 for i in range(0, 680, 8)})
            self.memory[node * 4096] = 1
            self.memory[node * 4096 + 8] = 4
            self.memory[node * 4096 + 216] = 1000 + node
            self.memory[node * 4096 + 224] = 2000 + node
            self.memory[node * 4096 + 576] = 4
        self.memory[4096 + 32] = left_flag
        self.memory[self.right * 4096 + 32] = right_flag
        self.memory[3 * 4096 + 32] = 1
        self.memory[3 * 4096 + 40] = operation
        self.memory[3 * 4096 + 48] = self.left
        self.memory[3 * 4096 + 56] = self.right
        a, b = caches if caches is not None else (left_flag, right_flag)
        self.memory[3 * 4096 + 72], self.memory[3 * 4096 + 80] = a, b
        if operation >= 3:
            self.memory[3 * 4096 + 280] = 100 + self.left if right_flag == 1 else 0
            self.memory[3 * 4096 + 288] = 100 + self.right
        self.calls = []
        self.critical = []
        self.expressions = {1: "left", 2: "right", 4: "grad"}
        self.serial = 10000
        self.fail_at = None
        self.geometry = 1
        self.binding = 1
        self.base_valid = 1
        self.shape = 1
        self.bad_saved = set()

    def call(self, name, args):
        self.calls.append(dict(function=name, arguments=list(args)))
        if name == "dptr":
            return args[1] * 4096
        if name == "getw":
            need(args[1] in self.memory, "no unspecified metadata read")
            return self.memory[args[1]]
        if name == "putw":
            need(args[1] in self.memory, "no unspecified metadata write")
            self.memory[args[1]] = args[2]
            return 0
        if name == "valid":
            return int(args[1] in (1, 2, 3, 4))
        if name == "f64ad_geometry":
            return self.geometry
        if name == "f64ad_binding_valid":
            return self.binding
        if name == "f64mmad2806_previous_f64ad_node_valid":
            return self.base_valid
        if name == "f64inplacead_leaf_valid":
            return int(self.base_valid == 1 and self.memory[args[1] * 4096 + 32] == 1)
        if name in ("f64divad_constant_leaf_valid", "f64binaryad_node_valid"):
            return self.programs[name].run(self, args)["returned"]
        if name == "gradient_shape_matches":
            return self.shape
        if name == "f64ad_saved_valid":
            return int(args[1] == 100 + args[2])
        if name == "graph_saved_check":
            need(args[1] != 0, "zero Saved must never be checked as present")
            if args[1] in self.bad_saved:
                self.memory[0] = 6
                return 0
            return 1
        if name == "terror":
            self.memory[0] = args[1]
            return 0
        if name == "node_retain":
            return 1
        if name == "saved_create":
            need(args[2] == 0, "unchanged Saved flag")
            return 100 + args[1]
        if name in ("f64divad_divide_tensor", "f64subad_negate_seed",
                    "f64binaryad_multiply_tensor", "f64binaryad_sum_computed",
                    "f64binaryad_computed_leaf", "release_backward_saved"):
            self.critical.append(dict(function=name, arguments=list(args)))
            if self.fail_at == len(self.critical):
                return 0
            if name == "release_backward_saved":
                return 1
            if name == "f64binaryad_computed_leaf":
                need(args[2] in self.expressions, "computed gradient exists")
                self.critical[-1]["expression"] = self.expressions[args[2]]
                return 1
            if name == "f64subad_negate_seed":
                need(args[1] == 6, "original negation opcode")
                expression = "(-" + self.expressions[args[2]] + ")"
            elif name == "f64binaryad_sum_computed":
                expression = "(" + self.expressions[args[1]] + "+" + self.expressions[args[2]] + ")"
            else:
                need(args[1] == (4 if name == "f64divad_divide_tensor" else 3), "original arithmetic opcode")
                expression = "(" + self.expressions[args[2]] + ("/" if args[1] == 4 else "*") + self.expressions[args[3]] + ")"
            self.serial += 1
            self.expressions[self.serial] = expression
            self.critical[-1]["expression"] = expression
            return self.serial
        raise AssertionError("unknown external helper is not assumed: " + name)

def review(parent_path, source_path, edits_path, inverse_path, provenance_path, output):
    parent_raw, actual_raw = read(parent_path, PARENT), read(source_path, ACTUAL)
    edits_raw = read(edits_path, EDITS)
    spec = json.loads(edits_raw)
    parent, actual = parent_raw.decode(), actual_raw.decode()
    old_order, old = functions(parent)
    order, new = functions(actual)
    need(len(old_order) == 3399 and len(order) == 3400, "complete populations")
    need(len(spec["edits"]) == 18 and len(spec["changed"]) == 4, "exact edit census")
    need(order == old_order + [spec["added"]], "every definition and its order")
    reconstructed = parent
    changes = {}
    for name in spec["changed"] + [spec["added"]]:
        basis_name = spec["added_basis"] if name == spec["added"] else name
        body = old[basis_name]
        rows = [r for r in spec["edits"] if r["name"] == name]
        for row in rows:
            need(body.count(row["before"]) == row["count"] == 1, "one exact edit: " + name)
            body = body.replace(row["before"], row["after"])
        need(body == new[name], "independent whole new body: " + name)
        restored = body
        for row in reversed(rows):
            need(restored.count(row["after"]) == 1, "one complete inverse site")
            restored = restored.replace(row["after"], row["before"])
        need(restored == old[basis_name], "whole inverse: " + name)
        changes[name] = dict(original=pin(restored), effective=pin(body), edits=len(rows))
        if name == spec["added"]:
            reconstructed += body
        else:
            need(reconstructed.count(old[name]) == 1, "one complete old body")
            reconstructed = reconstructed.replace(old[name], body)
    need(reconstructed.encode() == actual_raw, "whole new source exact")
    restored = actual[:-len(new[spec["added"]])]
    for name in spec["changed"]:
        need(restored.count(new[name]) == 1, "one current whole body")
        restored = restored.replace(new[name], old[name])
    need(restored.encode() == parent_raw, "whole parent restoration exact")
    unchanged = [n for n in old_order if n not in spec["changed"]]
    need(len(unchanged) == 3395 and all(old[n] == new[n] for n in unchanged), "all 3395 other functions")
    inverse_raw = read(inverse_path)
    inverse = json.loads(inverse_raw)
    need(set(inverse) == set(changes), "complete producer inverse census")
    for name, row in inverse.items():
        basis = spec["added_basis"] if row["added"] else name
        need(row["original_text"] == old[basis] and row["effective_text"] == new[name], "producer complete inverse text")
        need(row["original"] == pin(old[basis]) and row["effective"] == pin(new[name]), "producer complete inverse pins")
        need(row["edits"] == [{k: e[k] for k in ("after", "before", "count")} for e in spec["edits"] if e["name"] == name], "producer exact whole-body edit list; name is the containing object key")
    provenance_raw = read(provenance_path)
    provenance = json.loads(provenance_raw)
    need([r["function"] for r in provenance] == order, "complete producer provenance order")
    for row in provenance:
        name = row["function"]
        need(row["after"] == pin(new[name]), "all actual provenance bytes")
        if name in old:
            need(row["before"] == pin(old[name]), "all parent provenance bytes")
            need(row["changed"] == (name in spec["changed"]), "precise modified set")
    programs = {n: Program(new[n]) for n in [
        "binary", "f64binaryad_node_valid", "f64binaryad_saved_check",
        "f64binaryad_backward", "f64divad_constant_leaf_valid",
        "record_body", "saved_release"]}
    old_backward = Program(old["f64binaryad_backward"])
    results = {}
    dispatch_count = 0
    for op, dl, dr, fl, fr in itertools.product((0, 1, 2, 3, 4, 5, MASK), (0, 2, 4, 7), (0, 2, 4, 7), (0, 1, 2, MASK), (0, 1, 2, MASK)):
        m = Model(programs, fl, fr, op)
        m.memory[4096 + 576], m.memory[8192 + 576] = dl, dr
        observed = programs["binary"].run(m, [0, op, 1, 2], stop=("left_admit", "previous"))
        expected = dl == dr == 4 and (op in (1, 2, 3, 4) and fl == fr == 1 or op == 4 and (fl, fr) in ((1, 0), (0, 1)))
        need((observed["stopped"] == "left_admit") == expected, "exact changed dispatch partition")
        dispatch_count += 1
    results["dispatch"] = dict(cases=dispatch_count, operation_representatives=[0, 1, 2, 3, 4, 5, MASK],
        dtypes=[0, 2, 4, 7], flags=[0, 1, 2, MASK], newly_admitted_only_division_single_gradient=True)
    node_count = 0
    for op, fl, fr, cl, cr in itertools.product((0, 1, 2, 3, 4, 5, MASK), (0, 1, 2, MASK), (0, 1, 2, MASK), (0, 1, 2, MASK), (0, 1, 2, MASK)):
        m = Model(programs, fl, fr, op, (cl, cr))
        got = programs["f64binaryad_node_valid"].run(m, [0, 3])["returned"]
        expected = cl == fl and cr == fr and ((op in (1, 2, 3, 4) and fl == fr == 1) or (op == 4 and (fl, fr) in ((1, 0), (0, 1))))
        need(got == int(expected), "node actual/cache flag partition")
        node_count += 1
    results["node_flags"] = dict(cases=node_count, cache_equals_actual_required=True,
        original_geometry_binding_shape_and_leaf_validation_assumed_in_model=True)
    constant_count = 0
    for rank, count, base, offset in itertools.product((0, 1, 4, 5, MASK), (0, 1, 256, 257, MASK), (0, 1), (None, 32, 40, 360, 384, 392)):
        m = Model(programs, 0, 1)
        m.memory[4096], m.memory[4104], m.base_valid = rank, count, base
        if offset is not None:
            m.memory[4096 + offset] = 1
        got = programs["f64divad_constant_leaf_valid"].run(m, [0, 1])["returned"]
        need(got == int(rank <= 4 and count <= 256 and base == 1 and offset is None), "constant whole helper boundary")
        constant_count += 1
    results["constant_leaf"] = dict(cases=constant_count, full_old_validator_still_called=True,
        maximum_rank=4, maximum_numel=256, private_gradient_and_kind_and_requires_grad_must_be_zero=True,
        does_not_prove_original_validator_premises=True)
    saved_rows = []
    for fl, fr in ((1, 0), (0, 1), (1, 1)):
        m = Model(programs, fl, fr)
        for off in (280, 288, 296):
            m.memory[12288 + off] = 0
        got = programs["record_body"].run(m, [0, 3, 4, 1, 2])["returned"]
        expected = [1] if fr else []
        expected += [2]
        creates = [c["arguments"][1] for c in m.calls if c["function"] == "saved_create"]
        need(got == 3 and creates == expected, "unchanged actual record Saved dependencies")
        need(m.memory[12568] == (101 if fr else 0) and m.memory[12576] == 102, "Saved token positions")
        checks = []
        for bad in (None, 101, 102):
            q = Model(programs, fl, fr)
            if bad is not None:
                q.bad_saved.add(bad)
            got = programs["f64binaryad_saved_check"].run(q, [0, 3])["returned"]
            demanded = ([101] if fr else []) + [102]
            expect_ok = bad not in demanded
            need(got == int(expect_ok), "only needed Saved versions are tested")
            need(q.memory[0] == (0 if expect_ok else 6), "original Saved error value")
            checks.append(dict(bad_saved=bad, result=got, error=q.memory[0],
                checked=[c["arguments"][1] for c in q.calls if c["function"] == "graph_saved_check"]))
        q = Model(programs, fl, fr)
        q.memory[12288 + 328] = 1
        q.memory[12288 + 280] = q.memory[12288 + 288] = 0
        need(programs["f64binaryad_saved_check"].run(q, [0, 3])["returned"] == 0 and q.memory[0] == 5, "original freed error")
        saved_rows.append(dict(flags=[fl, fr], created_for_parents=creates, version_checks=checks, freed_error=5))
    q = Model(programs)
    need(programs["saved_release"].run(q, [0, 0])["returned"] == 1 and q.calls == [], "zero Saved release has no calls")
    results["Saved"] = dict(rows=saved_rows, unchanged_zero_release_success=True)
    backward_rows = []
    for fl, fr, shared, retain in itertools.product((0, 1), (0, 1), (False, True), (0, 1)):
        if not (fl or fr) or (shared and (fl, fr) != (1, 1)):
            continue
        m = Model(programs, fl, fr, shared=shared)
        args = [0, 3, 4, retain, m.left, m.right, 4]
        got = programs["f64binaryad_backward"].run(m, args, start="mul_or_divide")["returned"]
        need(got == 1, "successful symbolic route")
        left = "(grad/" + ("left" if shared else "right") + ")"
        right = "((-grad)*((left/" + ("left" if shared else "right") + ")/" + ("left" if shared else "right") + "))"
        expected = [(1, "(" + left + "+" + right + ")")] if shared else ([(1, left)] if fl else []) + ([(2, right)] if fr else [])
        actual_gradients = [(c["arguments"][1], c["expression"]) for c in m.critical if c["function"] == "f64binaryad_computed_leaf"]
        need(actual_gradients == expected, "exact derivative ordering and requested sides")
        release = [c for c in m.critical if c["function"] == "release_backward_saved"]
        need(len(release) == int(retain == 0), "retain/drop behavior")
        if fl == fr == 1:
            old_model = Model(programs, fl, fr, shared=shared)
            old_got = old_backward.run(old_model, args, start="mul_or_divide")["returned"]
            need(old_got == got and old_model.critical == m.critical, "both-gradient complete symbolic call trace unchanged")
        failures = []
        for failure_index in range(1, len(m.critical) + 1):
            f = Model(programs, fl, fr, shared=shared)
            f.fail_at = failure_index
            got_failed = programs["f64binaryad_backward"].run(f, args, start="mul_or_divide")["returned"]
            need(got_failed == 0 and len(f.critical) == failure_index, "immediate original zero-return propagation")
            need([c["function"] for c in f.critical] == [c["function"] for c in m.critical[:failure_index]], "no post-failure arithmetic or accumulation")
            failures.append(failure_index)
        backward_rows.append(dict(flags=[fl, fr], shared=shared, retain=retain, gradients=actual_gradients,
            full_symbolic_calls=m.critical, failed_helper_positions=failures))
    results["backward"] = dict(rows=backward_rows, floating_point_kernels_executed=False,
        both_gradient_call_order_exact_parent=True, conditional_zero_result_propagation=True)
    preserved_names = ["record_body", "history_original_record", "mixed_original_record", "f64inplacead_record",
        "f64binaryad_computed_leaf", "f64inplacead_gradient_layout", "f64savedfix_accumulate_body",
        "release_backward_saved", "dtype_original_release_backward_saved", "release_backward_saved_body",
        "saved_release", "f64divad_divide_tensor", "f64subad_negate_seed", "f64binaryad_multiply_tensor",
        "f64binaryad_sum_computed", "f64mmad2806_previous_f64ad_node_valid", "f64ad_saved_valid", "graph_saved_check"]
    need(all(old[n] == new[n] for n in preserved_names), "complete original arithmetic/record/accumulation/release helpers")
    for name in ("start", "seed_kind", "implicit", "explicit", "preflight", "seed", "one", "retained", "release", "drop", "yes", "zero", "bad", "shape"):
        need(programs["f64binaryad_backward"].blocks[name] == old_backward.blocks[name], "unchanged whole preflight/retain/error block")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    dependencies = {n: dict(pin=pin(new[n]), source=new[n]) for n in preserved_names}
    (output / "complete-reviewed-functions.json").write_bytes(encoded(dict(
        changes={n: dict(original_source=old[spec["added_basis"] if n == spec["added"] else n], effective_source=new[n]) for n in changes},
        unchanged_dependencies=dependencies)))
    (output / "finite-control-results.json").write_bytes(encoded(results))
    report = dict(schema="heptatorch.single-division3400-independent-source-review.r155.v1",
        status="PASS_COMPLETE_INVERSE_AND_FINITE_SOURCE_CONTROL_REVIEW",
        inputs={str(Path(p).resolve()): pin(read(p)) for p in (parent_path, source_path, edits_path, inverse_path, provenance_path)},
        source=pin(actual_raw), parent=pin(parent_raw), functions=3400, unchanged_parent_functions=3395,
        exact_edits=18, whole_parent_inverse_exact=True, whole_roundtrip_exact=True,
        all_definitions_and_order_accounted_for=True, producer_full_inverse_and_provenance_verified=True,
        changed_functions=changes, unchanged_dependency_pins={n: pin(new[n]) for n in preserved_names},
        finite_control_results=pin((output / "finite-control-results.json").read_bytes()),
        complete_reviewed_functions=pin((output / "complete-reviewed-functions.json").read_bytes()),
        branch_cases=dict(dispatch=dispatch_count, actual_and_cached_flags=node_count, constant_leaf=constant_count,
                          saved_configurations=len(saved_rows), backward_routes=len(backward_rows),
                          failed_helper_positions=sum(len(r["failed_helper_positions"]) for r in backward_rows)),
        conclusions=dict(new_single_gradient_dispatch_only_opcode4=True, saved_left_iff_right_gradient=True,
            saved_right_for_either_gradient=True, cached_flags_equal_actual_parent_flags=True,
            unrequested_derivative_skipped=True, original_both_gradient_symbolic_call_trace_unchanged=True,
            original_preflight_retain_release_and_error_blocks_unchanged=True),
        limitations=[
            "Finite source-control evaluation uses explicit admitted geometry/binding/leaf/shape premises and synthetic metadata.",
            "The symbolic arithmetic helpers do not calculate floating point values or model allocation, references, or Owner memory.",
            "Failure cases verify propagation conditional on an individual helper returning zero; they do not prove OOM/rollback.",
            "No current native, Torch, original runtime observer, or actual tensor lifecycle was executed.",
            "Rank<=4 and numel<=256 admission exceeds the four previously observed single-gradient examples; actual numerical qualification remains separate.",
            "No previous-image qualification, complete PyTorch parity, or global family invariant is transferred."],
        native_executed=False, Torch_executed=False, numerical_qualification=False,
        full_pytorch_rewrite_complete=False)
    (output / "report.json").write_bytes(encoded(report))
    return report

def main():
    parser = argparse.ArgumentParser()
    for name in ("parent", "source", "edits", "inverse", "provenance", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    attempts = []
    def audit(event, values):
        if event.startswith(("subprocess.", "os.exec", "os.posix_spawn", "socket.")) or event == "os.system":
            attempts.append(event)
            raise RuntimeError("data-only review rejects external execution/network")
    sys.addaudithook(audit)
    report = review(args.parent, args.source, args.edits, args.inverse, args.provenance, args.output)
    need(attempts == [], "no process/network attempts")
    print(json.dumps(dict(status=report["status"], source_sha256=report["source"]["sha256"],
                          cases=report["branch_cases"], forbidden_attempts=attempts), sort_keys=True))

if __name__ == "__main__":
    main()

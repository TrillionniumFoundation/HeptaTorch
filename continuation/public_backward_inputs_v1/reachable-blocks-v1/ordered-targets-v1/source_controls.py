"""Actual CPython SOURCE checks for native backward(inputs); no gradients computed."""
import ast
import inspect
import json
import re
import struct
import sys
import types
import warnings
from collections import UserDict

SCHEMA = "heptatorch.public-backward-inputs.source-controls.v1"
STATUS = "PASS_COMPLETE_BACKWARD_INPUTS_SOURCE_ONLY"
NAME = r"[A-Za-z_][A-Za-z_0-9]*"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def params(text):
    if not text:
        return []
    result = []
    for value in text.split(","):
        match = re.fullmatch("(" + NAME + "):(" + NAME + ")", value)
        need(match is not None, "complete typed parameter")
        result.append(match.groups())
    return result


def typed_functions(rows, signatures):
    """Check every block, SSA definition, branch and actual opcode in 21 bodies."""
    checks = []
    for row in rows:
        raw = row["body"]
        need(type(raw) is bytes and raw.endswith(b"\nend\n"), "whole terminated HIA function")
        lines = raw.decode("ascii", "strict").splitlines()
        header = re.fullmatch("fn (" + NAME + r")\(([^\n]*)\) -> \(([^\n]*)\) "
                              r"effects\(([^\n]*)\) entry\((" + NAME + r")\)", lines[0])
        need(header is not None and header[1] == row["name"], "whole HIA header")
        need(lines[-1] == "end", "one complete final end")
        function_args, function_results = params(header[2]), header[3].split(",") if header[3] else []
        blocks, by = [], {}
        for line in lines[1:-1]:
            match = re.fullmatch("block (" + NAME + r")\(([^)]*)\)", line)
            if match:
                need(match[1] not in by, "unique complete HIA block")
                block = dict(name=match[1], parameters=params(match[2]), lines=[])
                blocks.append(block)
                by[block["name"]] = block
            else:
                need(blocks, "instruction inside a complete block")
                blocks[-1]["lines"].append(line)
        need(header[5] in by and [p[1] for p in by[header[5]]["parameters"]]
             == [p[1] for p in function_args], "entry parameter types")
        seen = set()
        for block in blocks:
            for name, _ in block["parameters"]:
                need(name not in seen, "unique whole-function SSA parameter")
                seen.add(name)
        instructions, calls, max_parameters = 0, 0, 0
        for block in blocks:
            environment = dict(block["parameters"])
            max_parameters = max(max_parameters, len(environment))
            ended = False
            def operand(name):
                need(name in environment, "operand belongs to the current block")
                return environment[name]
            def values(text):
                return text.split(",") if text else []
            def branch(label, text):
                need(label in by, "declared branch destination")
                actual = [operand(name) for name in values(text)]
                need(actual == [kind for _, kind in by[label]["parameters"]], "complete branch argument types")
            for line in block["lines"]:
                need(not ended, "no instruction after the terminating operation")
                match = re.fullmatch(r"  (" + NAME + "):(" + NAME + r") = ([A-Za-z0-9_.]+)"
                                     r"\(([^)]*)\)(?: (.*))?", line)
                if match:
                    name, kind, operation, args, metadata = match.groups()
                    need(name not in seen, "unique whole-function SSA instruction")
                    argument_types = [operand(name) for name in values(args)]
                    if operation == "call":
                        value = json.loads(metadata)
                        need(type(value) is dict and set(value) == {"function"}
                             and type(value["function"]) is str and value["function"] in signatures,
                             "exact call target metadata")
                        signature = signatures[value["function"]]
                        need(argument_types == list(signature[0]) and list(signature[1]) == [kind],
                             "complete callee parameter and result ABI")
                        calls += 1
                    elif operation == "const":
                        value = json.loads(metadata)
                        need(not argument_types and type(value) is dict and set(value) == {"value"},
                             "exact constant metadata")
                        v = value["value"]
                        if kind in ("u64", "usize"):
                            need(type(v) is int and 0 <= v < 1 << 64, "whole unsigned integer constant")
                        else:
                            need(kind == "bool" and type(v) is bool, "exact boolean constant")
                    elif operation.startswith("compare."):
                        need(metadata is None and len(argument_types) == 2
                             and argument_types[0] == argument_types[1] and kind == "bool", "typed comparison")
                    elif operation in ("bool.and", "bool.or"):
                        need(metadata is None and kind == "bool" and argument_types == ["bool", "bool"],
                             "typed boolean operation")
                    elif operation == "select":
                        need(metadata is None and argument_types == ["bool", kind, kind], "typed select")
                    elif operation in ("int.add.wrap", "int.mul.wrap", "int.sub.wrap", "bit.and", "bit.or"):
                        need(metadata is None and kind == "u64" and argument_types == ["u64", "u64"],
                             "typed unsigned integer operation")
                    elif operation == "buffer.len":
                        need(metadata is None and kind == "usize" and len(argument_types) == 1
                             and argument_types[0] in ("mutbuf", "readbuf"), "typed buffer length")
                    else:
                        need(False, "unexpected opcode in fixed complete new or changed HIA body")
                    seen.add(name)
                    environment[name] = kind
                    instructions += 1
                    continue
                match = re.fullmatch(r"  branch (" + NAME + ") (" + NAME
                                     + r")\(([^)]*)\) (" + NAME + r")\(([^)]*)\)", line)
                if match:
                    need(operand(match[1]) == "bool", "boolean branch condition")
                    branch(match[2], match[3])
                    branch(match[4], match[5])
                    ended = True
                    continue
                match = re.fullmatch(r"  jump (" + NAME + r")\(([^)]*)\)", line)
                if match:
                    branch(match[1], match[2])
                    ended = True
                    continue
                match = re.fullmatch(r"  ret\(([^)]*)\)", line)
                if match:
                    need([operand(name) for name in values(match[1])] == function_results, "complete return ABI")
                    ended = True
                    continue
                need(False, "unparsed instruction in fixed whole HIA body")
            need(ended, "every complete HIA block terminates")
        need(0 < len(blocks) <= 256 and max_parameters <= 16, "unchanged original function limits")
        checks.append(dict(name=row["name"], blocks=len(blocks), ssa=len(seen),
                           instructions=instructions, calls=calls, max_block_parameters=max_parameters))
    return checks


def complete_hia_controls(A, packet, parsed_before, parsed_after, unit_rows, old_packet, delta):
    signatures = {}
    for _, _, parsed in unit_rows:
        for name, signature in parsed["signatures"].items():
            value = tuple(tuple(item.decode("ascii") for item in part) for part in signature)
            need(name not in signatures or signatures[name] == value, "global complete original ABI")
            signatures[name] = value
    rows = []
    for record in packet["new_functions"] + packet["changed_functions"]:
        name = record["name"]
        need(parsed_after["definitions"][name] == record["body"].encode()
             and A.same(A.identity(parsed_after["definitions"][name]), record["identity"]),
             "every checked function is the actual complete final body")
        rows.append(dict(name=name, body=parsed_after["definitions"][name]))
    observed = typed_functions(rows, signatures)
    need(A.same(observed, packet["complete_typed_SSA"]), "all21 independent typed SOURCE observations")
    for record in packet["changed_functions"]:
        name = record["name"]
        need(parsed_before["definitions"][name] == record["before_body"].encode(), "whole original changed function")
        current = record["before_body"]
        for edit in record["edits"]:
            need(type(edit["count"]) is int and edit["count"] > 0
                 and edit["old"] and edit["new"] and edit["old"] != edit["new"]
                 and current.count(edit["old"]) == edit["count"], "exact typed literal count")
            current = current.replace(edit["old"], edit["new"])
        need(current.encode() == parsed_after["definitions"][name], "whole current changed function derivation")
        for edit in reversed(record["edits"]):
            need(current.count(edit["new"]) == edit["count"], "complete inverse literal count")
            current = current.replace(edit["new"], edit["old"])
        need(current.encode() == parsed_before["definitions"][name], "whole changed function inverse")
    seed = next(row for row in rows if row["name"] == "backward_inputs_seed_v1")
    raw = seed["body"].decode()
    first_instruction = re.search(r"^  (" + NAME + "):(" + NAME + r") = ([^\n]+)$", raw, re.M)
    need(first_instruction is not None, "fixed seed mutation anchor")
    variants = [
        ("undefined-operand", raw.replace(first_instruction[0],
          first_instruction[0].replace("(", "(missing_operand,", 1), 1)),
        ("missing-end", raw[:-4]),
        ("duplicate-SSA", raw.replace(first_instruction[0], first_instruction[0] + "\n" + first_instruction[0], 1)),
        ("unknown-opcode", raw.replace(" = call(", " = unknown(", 1)),
        ("wrong-call-result", raw.replace(":u64 = call(", ":bool = call(", 1)),
        ("extra-after-return", re.sub(r"(?m)^(  ret\([^)]*\))$", r"\1\n  ret()", raw, count=1)),
        ("unknown-return-operand", re.sub(r"(?m)^  ret\([^)]*\)$", "  ret(missing_value)", raw, count=1)),
        ("wrong-entry-block", re.sub(r"entry\([^)]*\)", "entry(missing_entry)", raw, count=1)),
    ]
    mutants = []
    for name, changed in variants:
        need(changed != raw, "each exact real-body mutant changes source")
        try:
            typed_functions([dict(name=seed["name"], body=changed.encode())], signatures)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
            mutants.append(dict(name=name, complete_changed_body=A.identity(changed.encode()),
                                error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("real-body HIA SOURCE mutation was accepted: " + name)
    need(len(mutants) == 8, "all eight distinct actual-body mutations rejected")
    reachability = reachability_controls(A, packet, parsed_after, old_packet, delta, signatures)
    return dict(complete21_typed_checks=observed, complete_eight_rejections=mutants,
                complete_reachability_controls=reachability,
                original_compiler_limits_preserved=True, gradients_computed=False,
                actual_HIA=False, actual_Torch=False, native_numeric_qualification=False)

def function_cfg(A, raw):
    need(type(raw) is bytes and raw.endswith(b"\nend\n"), "whole CFG body")
    text = raw.decode("ascii", "strict")
    lines = text.splitlines()
    match = re.fullmatch("fn (" + NAME + r")\(([^\n]*)\) -> \(([^\n]*)\) "
                         r"effects\(([^\n]*)\) entry\((" + NAME + r")\)", lines[0])
    need(match is not None and lines[-1] == "end", "whole CFG function envelope")
    blocks, content = [], {}
    for line in lines[1:-1]:
        block = re.fullmatch("block (" + NAME + r")\(([^)]*)\)", line)
        if block:
            need(block[1] not in content, "unique CFG block")
            blocks.append(block[1])
            content[block[1]] = [line]
        else:
            need(blocks and line.startswith("  "), "complete CFG block content")
            content[blocks[-1]].append(line)
    need(match[5] in content and blocks and len(blocks) <= 256, "unchanged CFG entry and block cap")
    need(lines[0] + "\n" + "".join("\n".join(content[name]) + "\n" for name in blocks) + "end\n" == text,
         "complete CFG byte coverage")
    edges = {}
    for name in blocks:
        need(len(content[name]) >= 2, "nonempty CFG block")
        last = content[name][-1]
        branch = re.fullmatch(r"  branch (" + NAME + ") (" + NAME
                              + r")\(([^)]*)\) (" + NAME + r")\(([^)]*)\)", last)
        jump = re.fullmatch(r"  jump (" + NAME + r")\(([^)]*)\)", last)
        returned = re.fullmatch(r"  ret\(([^)]*)\)", last)
        need(sum(value is not None for value in (branch, jump, returned)) == 1,
             "complete CFG terminator")
        destinations = [branch[2], branch[4]] if branch else [jump[1]] if jump else []
        need(all(target in content for target in destinations), "all CFG destinations declared")
        edges[name] = destinations
    reached, pending = set(), [match[5]]
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.extend(edges[name])
    return dict(name=match[1], identity=A.identity(raw), header=lines[0], entry=match[5],
                block_order=blocks, edges=edges, reachable=[name for name in blocks if name in reached],
                unreachable=[name for name in blocks if name not in reached],
                block_identities={name: A.identity(("\n".join(content[name]) + "\n").encode())
                                  for name in blocks})


def require_reachable(A, raw):
    result = function_cfg(A, raw)
    need(not result["unreachable"], "every declared block reachable from entry")
    return result


def repair_provenance(A, old_packet, packet, delta, old_unit, new_unit, old_manifest,
                      new_manifest, baseline_runtime, current_runtime, lineage):
    need(set(lineage) == {"function_delta", "original_packet", "original_unit",
                         "original_manifest", "original_runtime"}, "exact reachability lineage fields")
    need(delta["schema"] == "heptatorch.public-backward-inputs.unreachable-block-repair.v1"
         and delta["status"] == "SOURCE_CANDIDATE_ACTUAL_COMPILATION_PENDING"
         and A.same(delta["original_packet"], lineage["original_packet"])
         and A.same(delta["original_unit"], lineage["original_unit"]),
         "complete fixed original compiler refusal source")
    need(A.same(A.identity(old_unit), {key: lineage["original_unit"][key]
                                      for key in ("blob_sha", "bytes", "sha256")})
         and A.same(A.identity(new_unit), {key: delta["candidate_unit"][key]
                                         for key in ("blob_sha", "bytes", "sha256")}),
         "both whole module identities before any repair projection")
    fixed = [
        ("backward_inputs_check_node_v1", "42", "43"),
        ("backward_inputs_release_saved_v1", "68", "69"),
    ]
    need([row["name"] for row in delta["changes"]] == [item[0] for item in fixed]
         and len(old_packet["new_functions"]) == len(packet["new_functions"]) == 19,
         "only the two declared original unreachable blocks")
    expected = json.loads(json.dumps(old_packet))
    restored = new_unit
    for row, (name, value, following) in zip(delta["changes"], fixed):
        old = next(item for item in old_packet["new_functions"] if item["name"] == name)
        after = next(item for item in packet["new_functions"] if item["name"] == name)
        removed = 'block done()\n  v' + value + ':u64 = const() {"value":1}\n  ret(v' + value + ')\n'
        anchor = "block invariant(v" + following + ":mutbuf)\n"
        need(row["before_body"] == old["body"] and row["body"] == after["body"]
             and row["removed_block"] == removed
             and A.same(row["edit"], dict(old=removed + anchor, new=anchor, count=1))
             and A.same(A.identity(row["before_body"].encode()), row["before_identity"])
             and A.same(A.identity(row["body"].encode()), row["after_identity"]),
             "exact complete two-function byte derivation")
        need(old["body"].count(removed + anchor) == 1 and after["body"].count(anchor) == 1
             and old["body"].replace(removed + anchor, anchor) == after["body"]
             and after["body"].replace(anchor, removed + anchor) == old["body"],
             "entire function forward and inverse without changing reachable bytes")
        need(old_unit.count(old["body"].encode()) == 1 and restored.count(after["body"].encode()) == 1,
             "unique whole original and candidate functions in module")
        restored = restored.replace(after["body"].encode(), old["body"].encode())
        target = next(item for item in expected["new_functions"] if item["name"] == name)
        target["body"], target["identity"] = row["body"], row["after_identity"]
        target["edits"].append(row["edit"])
        typed = next(item for item in expected["complete_typed_SSA"] if item["name"] == name)
        for key in ("blocks", "ssa", "instructions"):
            typed[key] -= 1
    need(restored == old_unit, "every module byte restored including imports and exports")
    unit = next(row for row in expected["units"] if row["name"] == "public_backward_inputs_v1")
    unit["pin"] = delta["candidate_unit"]
    stats = next(row for row in expected["unit_stats"] if row["name"] == "public_backward_inputs_v1")
    stats["blocks"] -= 2
    stats["instructions"] -= 2
    stats["bytes"] -= 112
    for key in ("after_runtime_counts", "runtime_delta"):
        expected[key]["blocks"] -= 2
        expected[key]["instructions"] -= 2
    need(A.same(expected, packet), "entire packet differs only by exact two-block repair and derived identities")
    prior = baseline_runtime
    for row in old_packet["changed_functions"]:
        old, new = row["before_body"].encode(), row["body"].encode()
        need(prior.count(old) == 1, "unique original aggregate function")
        prior = prior.replace(old, new)
    prior += b"".join(row["body"].encode() for row in old_packet["new_functions"])
    need(A.same(A.identity(prior), lineage["original_runtime"]), "whole original failed d570 aggregate")
    inverse = current_runtime
    for row in reversed(delta["changes"]):
        need(inverse.count(row["body"].encode()) == 1, "unique repaired aggregate body")
        inverse = inverse.replace(row["body"].encode(), row["before_body"].encode())
    need(inverse == prior, "whole current runtime inverse restores exact failed aggregate")
    manifest = json.loads(json.dumps(old_manifest))
    manifest["runtime"] = dict(path="runtime.hepta", sha256=A.identity(current_runtime)["sha256"],
                              **packet["after_runtime_counts"])
    entry = next(row for row in manifest["units"] if row["name"] == "public_backward_inputs_v1")
    entry["sha256"] = delta["candidate_unit"]["sha256"]
    need(A.same(manifest, new_manifest), "entire manifest changes only this module and derived aggregate")
    return dict(original_runtime=A.identity(prior), candidate_runtime=A.identity(current_runtime),
                original_unit=A.identity(old_unit), candidate_unit=A.identity(new_unit),
                original_packet=lineage["original_packet"], complete_function_delta=delta,
                whole_packet_module_aggregate_and_manifest_inverses=True,
                original19_names_and_signatures_preserved=True,
                original_external_call_sites_preserved=True,
                actual_HIA_compilation=False, native_numeric_qualification=False)


def reachability_controls(A, packet, parsed_after, old_packet, delta, signatures):
    need(len(packet["new_functions"]) == len(old_packet["new_functions"]) == 19,
         "all nineteen complete new functions, not only the repaired pair")
    observed, original, rejected = [], [], []
    names = [row["name"] for row in packet["new_functions"]]
    need(names == [row["name"] for row in old_packet["new_functions"]], "original new-function order retained")
    for before, after in zip(old_packet["new_functions"], packet["new_functions"]):
        body = parsed_after["definitions"][after["name"]]
        need(body == after["body"].encode(), "actual final parsed function is checked")
        observed.append(require_reachable(A, body))
        original.append(function_cfg(A, before["body"].encode()))
    need([(row["name"], row["unreachable"]) for row in original if row["unreachable"]]
         == [("backward_inputs_check_node_v1", ["done"]),
             ("backward_inputs_release_saved_v1", ["done"])],
         "exact two original unreachable-block defects")
    for row in delta["changes"]:
        name = row["name"]
        before = row["before_body"].encode()
        after = row["body"].encode()
        current_graph, old_graph = function_cfg(A, after), function_cfg(A, before)
        need(old_graph["header"] == current_graph["header"] and old_graph["entry"] == current_graph["entry"]
             and [block for block in old_graph["block_order"] if block != "done"]
                 == current_graph["block_order"]
             and all(A.same(old_graph["block_identities"][block], current_graph["block_identities"][block])
                     and A.same(old_graph["edges"][block], current_graph["edges"][block])
                     for block in current_graph["block_order"]),
             "all reachable block bytes, CFG edges and original function ABI unchanged")
        need(after.count(row["edit"]["new"].encode()) == 1, "one exact dead-block reinsertion anchor")
        mutant = after.replace(row["edit"]["new"].encode(), row["edit"]["old"].encode())
        need(mutant == before, "negative control restores the whole original refused function")
        typed_observation = typed_functions([dict(name=name, body=mutant)], signatures)
        try:
            require_reachable(A, mutant)
        except ValueError as error:
            need(str(error) == "every declared block reachable from entry", "precise original CFG refusal")
            rejected.append(dict(name=name + ".original-unreachable-done", body=A.identity(mutant),
                original_typed_gate_still_accepts=typed_observation, complete_graph=old_graph,
                error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("original unreachable block accepted by new SOURCE control")
    need(len(observed) == 19 and len(rejected) == 2, "complete nineteen positive and two original negative controls")
    return dict(complete19_current_graphs=observed, complete19_original_graphs=original,
                complete_two_original_rejections=rejected, all_reachable_blocks_retained=True,
                actual_CPython_SOURCE_only=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False)


class Gate:
    def __init__(self):
        self.depth = 0
    def __enter__(self):
        self.depth += 1
        return self
    def __exit__(self, *args):
        self.depth -= 1


def input_observation(package, form, names=("x",), *, seed=False, retain=None,
                      create=False, dtype="float32", requires=True, native_status=None,
                      reply="valid", cross_session=False, released=False, warning=False,
                      target_requires=None, target_leaves=None, retain_status=None, retain_reply="valid"):
    tensor_module = sys.modules[package.__name__ + "._tensor"]
    wire = sys.modules[package.__name__ + "._native"]
    calls, frames, warning_depths = [], [], []

    class Session:
        def __init__(self):
            self._gate = Gate()
            self.closed = False
            self._requires_partial_backward = False
            self.native = self
            self.warning_reads = 0
            self.objects = {}
        def _handle(self, tensor):
            if not isinstance(tensor, package.Tensor):
                raise TypeError("SOURCE session requires a real public Tensor")
            if tensor._session is not self or tensor._released:
                raise ValueError("SOURCE session rejects foreign or released public Tensor")
            return tensor._handle
        def _take_gradient_layout_warning(self):
            self.warning_reads += 1
            warning_depths.append(self._gate.depth)
            return "SOURCE warning snapshot" if warning else None
        def command(self, *args):
            need(self._gate.depth > 0, "all native protocol calls occur under the public session gate")
            calls.append(list(args))
            packet = wire._encode([args])
            need(len(packet) == 96, "complete original 96-byte request")
            magic, reserved = (b"HTINSP01", 1) if args[0] == 96 else (b"HTORCH03", 0)
            expected = magic + struct.pack("<3Q", 1, 96, reserved)
            expected += struct.pack("<8Q", *args, *([0] * (8 - len(args))))
            need(packet == expected, "independent full original protocol packet")
            frames.append(packet.hex())
            if args[0] in (13, 96):
                spec = self.objects[args[1]]
                code = getattr(package, spec["dtype"]).value
                width = getattr(package, spec["dtype"]).itemsize
                if args[0] == 13:
                    words = [0, 1, int(spec["requires"])] + [0] * 8
                    words += [100 + args[1], 200 + args[1], 0, 0, width]
                    need(len(words) == 16, "complete original16-word base metadata")
                    return types.SimpleNamespace(opcode=13, value=args[1], payload=struct.pack("<16Q", *words))
                need(args == (96, args[1], 6), "actual physical query6 only")
                return types.SimpleNamespace(opcode=96, value=code,
                    payload=struct.pack("<5Q", code, width, 1, 1, 0))
            if args[0] == 93:
                need(args == (93, args[1]) and args[1] in self.objects,
                     "one complete original retain_grad command and actual public handle")
                spec = self.objects[args[1]]
                need(spec["requires"], "requires_grad=False is refused before native retain_grad")
                if retain_status is not None:
                    raise wire.NativeError(retain_status)
                if retain_reply == "valid" and not spec["leaf"]:
                    spec["retained"] = True
                return types.SimpleNamespace(opcode=93,
                    value=0 if retain_reply == "value" else 1,
                    payload=b"x" if retain_reply == "payload" else b"")
            need(args[0] == 142, "only actual metadata, ordered retain_grad and mode1 backward protocol")
            if native_status is not None:
                raise wire.NativeError(native_status)
            return types.SimpleNamespace(opcode=141 if reply == "opcode" else 142,
                value=1 if reply == "value" else 0, payload=b"x" if reply == "payload" else b"")

    session = Session()
    objects = {}
    for index, name in enumerate(("output", "x", "y", "gradient")):
        handle = (1 << 32) | (1 << 24) | (100 + index)
        value = package.Tensor(session, handle, _key=tensor_module._TOKEN)
        objects[name] = value
        session.objects[handle] = dict(name=name, dtype=dtype if name == "x" else "float32",
                                       requires=(target_requires or {}).get(
                                           name, requires if name == "x" else True),
                                       leaf=(target_leaves or {}).get(name, True), retained=False)
    if cross_session:
        objects["x"]._session = Session()
    if released:
        objects["x"]._released = True
    selected = [objects[name] if name in objects else object() for name in names]
    if form == "tensor":
        inputs = selected[0]
    elif form == "tuple":
        inputs = tuple(selected)
    elif form == "list":
        inputs = selected
    elif form == "dict":
        inputs = {str(index): item for index, item in enumerate(selected)}
    elif form == "dict-values":
        inputs = {str(index): item for index, item in enumerate(selected)}.values()
    elif form == "generator":
        inputs = (value for value in selected)
    elif form == "mapping":
        inputs = UserDict({str(index): item for index, item in enumerate(selected)})
    elif form == "noniterable":
        inputs = 7
    else:
        raise ValueError("unknown finite SOURCE input form")
    caught_warnings = []
    def warn(message, *args, **kwargs):
        caught_warnings.append(dict(message=str(message), depth=session._gate.depth))
    old_warn = warnings.warn
    warnings.warn = warn
    try:
        try:
            value = objects["output"].backward(objects["gradient"] if seed else None,
                        retain_graph=retain, create_graph=create, inputs=inputs)
            outcome = dict(kind="returned", return_is_None=value is None)
        except (TypeError, ValueError, RuntimeError, NotImplementedError) as error:
            outcome = dict(kind="raised", error_type=type(error).__name__, error_message=str(error))
    finally:
        warnings.warn = old_warn
    need(session._gate.depth == 0, "all nested public metadata and session gates released")
    return dict(form=form, target_names=list(names), seed=seed, retain=retain, create=create,
                dtype=dtype, requires=requires, native_status=native_status, reply=reply,
                cross_session=cross_session, released=released, warning=warning,
                outcome=outcome, commands=calls, complete_original_encoder_frames=frames,
                warning_reads=session.warning_reads, warning_snapshot_depths=warning_depths,
                user_warnings=caught_warnings,
                ordered_retains={spec["name"]: spec["retained"] for spec in session.objects.values()},
                target_requires=target_requires, target_leaves=target_leaves,
                retain_status=retain_status, retain_reply=retain_reply)


def input_controls(package):
    rows = []
    for form, names in (("tensor", ("x",)), ("tuple", ("x",)), ("list", ("x", "y")),
                        ("dict", ("x", "y")), ("dict-values", ("x",)),
                        ("generator", ("x", "y")), ("tuple", ("x", "x"))):
        for retain in (None, False, True):
            for seed in (False, True):
                row = input_observation(package, form, names, retain=retain, seed=seed)
                commands = [value for value in row["commands"] if value[0] == 142]
                first = (1 << 32) | (1 << 24) | 101
                second = 0 if len(names) == 1 else first if names[1] == "x" else first + 1
                expected = [142, first - 1, first + 2 if seed else 0, first, second,
                            len(names), 1 if retain is True else 0, 1]
                need(row["outcome"] == dict(kind="returned", return_is_None=True)
                     and commands == [expected] and row["warning_reads"] == 1
                     and row["warning_snapshot_depths"] == [1] and row["user_warnings"] == [],
                     "complete actual public mode1 routing with exact seed/target/count/retain/mode")
                expected_retains = [[93, first if name == "x" else first + 1] for name in names]
                need([value for value in row["commands"] if value[0] == 93] == expected_retains
                     and all(not value for value in row["ordered_retains"].values()),
                     "all selected leaf targets use original ordered native retain_grad no-op")
                rows.append(dict(id="route-" + str(len(rows)), **row))
    refusals = [
        dict(form="tuple", names=()),
        dict(form="tuple", names=("x", "y", "x")),
        dict(form="list", names=("foreign",)),
        dict(form="mapping"), dict(form="noniterable"),
        dict(form="tensor", dtype="float64"), dict(form="tensor", dtype="int64"),
        dict(form="tensor", requires=False), dict(form="tensor", cross_session=True),
        dict(form="tensor", released=True), dict(form="tensor", create=True),
        dict(form="tensor", create=1), dict(form="tensor", retain=1),
        dict(form="tensor", retain="True"),
    ]
    rejected = []
    for spec in refusals:
        row = input_observation(package, **spec)
        need(row["outcome"]["kind"] == "raised"
             and not any(value[0] == 142 for value in row["commands"])
             and row["warning_reads"] == 0, "invalid finite interface refuses before any mode1 call")
        rejected.append(dict(id="refusal-" + str(len(rejected)), **row))
    errors = []
    for status in (5, 6, 10, 12):
        row = input_observation(package, "tensor", native_status=status)
        need(row["outcome"]["kind"] == "raised" and row["outcome"]["error_type"] == "RuntimeError"
             and len([value for value in row["commands"] if value[0] == 142]) == 1
             and row["warning_snapshot_depths"] == [1], "actual native status converted after full warning snapshot")
        errors.append(dict(id="native-status-" + str(status), **row))
    malformed = []
    for kind in ("opcode", "value", "payload"):
        row = input_observation(package, "tensor", reply=kind)
        need(row["outcome"]["kind"] == "raised" and row["outcome"]["error_type"] == "ProtocolError",
             "malformed whole mode1 reply is rejected")
        malformed.append(dict(id="reply-" + kind, **row))
    warning = input_observation(package, "tensor", warning=True)
    need(warning["outcome"] == dict(kind="returned", return_is_None=True)
         and warning["warning_snapshot_depths"] == [1]
         and warning["user_warnings"] == [dict(message="SOURCE warning snapshot", depth=0)],
         "user warning hook runs only after the session gate is released")
    return dict(routes=rows, refusals=rejected, native_status_errors=errors,
                invalid_replies=malformed, warning=warning,
                total=len(rows) + len(rejected) + len(errors) + len(malformed) + 1)


def ordered_target_controls(package):
    """Exercise actual public Python/encoder ordering with a SOURCE-only native adapter."""
    specifications = [
        ("one-nonleaf", dict(form="tensor", target_leaves={"x": False}),
         ["x"], {"x": True}, "returned", None),
        ("duplicate-nonleaf", dict(form="tuple", names=("x", "x"), target_leaves={"x": False}),
         ["x", "x"], {"x": True}, "returned", None),
        ("nonleaf-before-requires-false", dict(form="tuple", names=("x", "y"),
             target_requires={"y": False}, target_leaves={"x": False}),
         ["x"], {"x": True}, "raised", "RuntimeError"),
        ("requires-false-before-nonleaf", dict(form="tuple", names=("x", "y"),
             target_requires={"x": False}, target_leaves={"y": False}),
         [], {}, "raised", "RuntimeError"),
        ("leaf-before-requires-false", dict(form="list", names=("x", "y"),
             target_requires={"y": False}),
         ["x"], {}, "raised", "RuntimeError"),
        ("requires-false-before-leaf", dict(form="list", names=("x", "y"),
             target_requires={"x": False}),
         [], {}, "raised", "RuntimeError"),
        ("two-nonleaf", dict(form="dict", names=("x", "y"),
             target_leaves={"x": False, "y": False}),
         ["x", "y"], {"x": True, "y": True}, "returned", None),
        ("nonleaf-and-leaf", dict(form="generator", names=("x", "y"),
             target_leaves={"x": False}),
         ["x", "y"], {"x": True}, "returned", None),
        ("native-Saved-error-after-retain", dict(form="tuple", names=("x", "y"),
             target_leaves={"x": False, "y": False}, native_status=6),
         ["x", "y"], {"x": True, "y": True}, "raised", "RuntimeError"),
        ("native-released-error-after-retain", dict(form="tensor",
             target_leaves={"x": False}, native_status=10),
         ["x"], {"x": True}, "raised", "RuntimeError"),
        ("invalid-retain-value", dict(form="tensor", target_leaves={"x": False},
             retain_reply="value"),
         ["x"], {}, "raised", "ProtocolError"),
        ("invalid-retain-payload", dict(form="tensor", target_leaves={"x": False},
             retain_reply="payload"),
         ["x"], {}, "raised", "ProtocolError"),
    ]
    rows = []
    first = (1 << 32) | (1 << 24) | 101
    handles = {"x": first, "y": first + 1}
    for name, kwargs, order, retained, kind, error in specifications:
        row = input_observation(package, **kwargs)
        expected_state = {name: retained.get(name, False)
                          for name in ("output", "x", "y", "gradient")}
        expected_calls = [[93, handles[name]] for name in order]
        actual_calls = [args for args in row["commands"] if args[0] == 93]
        mode1 = [args for args in row["commands"] if args[0] == 142]
        reaches_mode1 = kind == "returned" or kwargs.get("native_status") is not None
        need(row["outcome"]["kind"] == kind and row["ordered_retains"] == expected_state
             and actual_calls == expected_calls and len(mode1) == int(reaches_mode1)
             and row["warning_reads"] == int(reaches_mode1),
             "complete ordered retain prefix, refusal position and post-call state: " + name)
        if error is not None:
            need(row["outcome"]["error_type"] == error,
                 "exact public exception type after the completed retain prefix: " + name)
        if "requires-false" in name:
            need(row["outcome"]["error_message"]
                 == "can't retain_grad on Tensor that has requires_grad=False",
                 "original exact requires-grad error retained")
        rows.append(dict(id=name, **row))
    need(len(rows) == 12, "all twelve ordered target SOURCE observations")
    return rows


def input_semantic_projection(value):
    """Compare every original64 observation, allowing only inserted retain commands."""
    def row(record):
        keep = {key: item for key, item in record.items() if key not in
                {"ordered_retains", "target_requires", "target_leaves",
                 "retain_status", "retain_reply"}}
        indices = [i for i, args in enumerate(record["commands"]) if args[0] != 93]
        keep["commands"] = [record["commands"][i] for i in indices]
        keep["complete_original_encoder_frames"] = [
            record["complete_original_encoder_frames"][i] for i in indices]
        return keep
    return dict(routes=[row(item) for item in value["routes"]],
                refusals=[row(item) for item in value["refusals"]],
                native_status_errors=[row(item) for item in value["native_status_errors"]],
                invalid_replies=[row(item) for item in value["invalid_replies"]],
                warning=row(value["warning"]), total=value["total"])


def client_controls(A, repository, before14, after14, loader, old_controls, delta,
                    previous_controls, previous_tensor):
    tensor = "heptatorch/_tensor.py"
    need(set(before14) == set(after14) and len(before14) == 14
         and all(before14[name] == after14[name] for name in before14 if name != tensor),
         "complete original13 byte sources remain identical")
    forward = before14[tensor].decode()
    for edit in delta["edits"]:
        need(type(edit["count"]) is int and edit["count"] > 0
             and edit["old"] and edit["new"] and edit["old"] != edit["new"]
             and forward.count(edit["old"]) == edit["count"], "declared complete client literal")
        forward = forward.replace(edit["old"], edit["new"])
    need(forward.encode() == after14[tensor], "complete actual new client forward derivation")
    for edit in reversed(delta["edits"]):
        need(forward.count(edit["new"]) == edit["count"], "whole inverse client literal")
        forward = forward.replace(edit["new"], edit["old"])
    need(forward.encode() == before14[tensor], "complete client byte inverse")
    edit = delta["ordered_target_edit"]
    need(set(edit) == {"old", "new", "count"} and type(edit["count"]) is int
         and edit["count"] == 1 and edit["old"] and edit["new"] and edit["old"] != edit["new"]
         and after14[tensor].count(edit["new"].encode()) == 1
         and after14[tensor].replace(edit["new"].encode(), edit["old"].encode()) == previous_tensor
         and A.same(A.identity(previous_tensor),
                    {key: delta["ordered_target_predecessor"][key]
                     for key in ("blob_sha", "bytes", "sha256")}),
         "complete original e810 endpoint and exact sole ordered-target production inverse")
    predecessor = dict(after14)
    predecessor[tensor] = previous_tensor
    with loader.import_client(predecessor, repository, "inputs_source_previous_targets") as package:
        original64 = previous_controls.input_controls(package)
        original_order = [
            input_observation(package, "tuple", ("x", "y"),
                              target_requires={"y": False}, target_leaves={"x": False}),
            input_observation(package, "tuple", ("x", "y"),
                              target_requires={"x": False}, target_leaves={"y": False}),
        ]
        need(original64["total"] == 64 and all(
             row["outcome"]["kind"] == "raised"
             and row["outcome"]["error_message"]
                 == "can't retain_grad on Tensor that has requires_grad=False"
             and not any(row["ordered_retains"].values())
             and not any(args[0] in (93, 142) for args in row["commands"])
             for row in original_order),
             "old64 complete and original all-target prevalidation reproduces missing retain prefix")
    with loader.import_client(before14, repository, "inputs_source_original_None") as package:
        previous = old_controls.exercise(package)
        old_controls.require_after(package, previous)
    with loader.import_client(after14, repository, "inputs_source_current") as package:
        preserved = old_controls.exercise(package)
        old_controls.require_after(package, preserved)
        need(A.same(previous, preserved) and len(preserved) == 108,
             "all108 original None/False/True/seed/error SOURCE observations unchanged")
        observations = input_controls(package)
        need(observations["total"] == 64 and len(observations["routes"]) == 42,
             "exact42 routing,14 refusals,4 error,3 reply and1 warning observations")
        need(A.same(original64, input_semantic_projection(observations)),
             "all original64 input/outcome/metadata/warning observations preserved except exact retain calls")
        ordered = ordered_target_controls(package)
    variants = [
        ("mode-zero", "len(targets), retain, 1)", "len(targets), retain, 0)"),
        ("wrong-target-count", "len(targets), retain, 1)", "1, retain, 1)"),
        ("drop-seed", "142, handle, seed, first, second,", "142, handle, 0, first, second,"),
        ("force-retain", "len(targets), retain, 1)", "len(targets), 1, 1)"),
        ("wrong-target-order", "142, handle, seed, first, second,", "142, handle, seed, second, first,"),
        ("wrong-opcode", "142, handle, seed, first, second,", "141, handle, seed, first, second,"),
    ]
    mutants = []
    for ordinal, (name, old, new) in enumerate(variants):
        raw = after14[tensor].decode()
        need(raw.count(old) == 1 and old != new, "one precise live public mode1 mutation")
        altered = dict(after14)
        altered[tensor] = raw.replace(old, new).encode()
        with loader.import_client(altered, repository, "inputs_source_mutant_" + str(ordinal)) as package:
            try:
                input_controls(package)
            except ValueError as error:
                mutants.append(dict(name=name, complete_mutant_tensor=A.identity(altered[tensor]),
                                    error_type=type(error).__name__, error_message=str(error)))
            else:
                raise ValueError("actual public interface mutation accepted: " + name)
    ordering_variants = [
        ("all-target-prevalidation", edit["new"], edit["old"]),
        ("reverse-retain-order", "            for target in selected:\n",
         "            for target in reversed(selected):\n"),
        ("omit-native-retain", "                target.retain_grad()\n", "                pass\n"),
    ]
    ordering_mutants = []
    for ordinal, (name, old, new) in enumerate(ordering_variants):
        raw = after14[tensor].decode()
        need(raw.count(old) == 1 and old != new, "one exact ordered-target public mutation")
        altered = dict(after14)
        altered[tensor] = raw.replace(old, new).encode()
        with loader.import_client(altered, repository, "inputs_order_mutant_" + str(ordinal)) as package:
            try:
                ordered_target_controls(package)
            except ValueError as error:
                ordering_mutants.append(dict(name=name, complete_mutant_tensor=A.identity(altered[tensor]),
                    error_type=type(error).__name__, error_message=str(error)))
            else:
                raise ValueError("ordered-target mutation accepted: " + name)
    need(len(ordering_mutants) == 3, "all three actual public ordering mutations rejected")
    return dict(complete_original108=preserved, original_population=108,
                complete_new64=observations, new_population=64,
                actual_six_mutations_rejected=mutants, mutant_total=6,
                complete_predecessor64=original64,
                complete_predecessor_order_counterexamples=original_order,
                complete_ordered_target12=ordered, ordered_target_population=12,
                actual_three_ordering_mutations_rejected=ordering_mutants, ordering_mutant_total=3,
                original64_semantic_projection_exact=True, total_current_client_observations=184,
                other_thirteen_complete_files_identical=True,
                actual_CPython=True, synthetic_protocol_boundary=True,
                actual_HIA=False, actual_Torch=False, gradients_computed=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)

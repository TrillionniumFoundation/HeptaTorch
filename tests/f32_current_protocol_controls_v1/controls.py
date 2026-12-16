"""Current60011 protocol controls using the unchanged actual transport and Owner rollback checks."""
import ast
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT = {"bytes":4033,"sha256":"00fb02b5a9f990a6af947c2653431763eec2d499fce53c4936947ab417e466ed"}


def need(ok, reason):
    if not ok:
        raise ValueError("current F32 protocol controls: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def complete_read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "one physical regular source")
    raw = path.read_bytes()
    after = path.lstat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mode, before.st_mtime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mode, after.st_mtime_ns)
         and len(raw) == before.st_size, "complete source read with stable identity")
    return raw, stat.S_IMODE(before.st_mode)


def function_source(raw, name, path):
    tree = ast.parse(raw, filename=str(path))
    matches = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(matches) == 1 and not matches[0].decorator_list, "one complete undecorated top-level function")
    node = matches[0]
    lines = raw.splitlines(keepends=True)
    return b"".join(lines[node.lineno - 1:node.end_lineno])


def source_proof(lifecycle):
    contract_path = HERE / "source-edits.json"
    contract_raw, contract_mode = complete_read(contract_path)
    need(identity(contract_raw) == CONTRACT, "entire fixed current-control derivation")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.f32-current-protocol-controls.source-derivation.v1",
         "current protocol control derivation schema")
    current_raw, current_mode = complete_read(Path(__file__))
    original_files = {}
    for relative, expected in contract["original_files"].items():
        raw, mode = complete_read(ROOT / relative)
        need(identity(raw) == expected, "entire unchanged original control source")
        original_files[relative] = (raw, mode)
    need(Path(lifecycle.__file__).resolve(strict=True) ==
             (ROOT / "tests/acquire2440_f32_public_ad_lifecycle_v4/lifecycle.py").resolve(strict=True)
         and Path(lifecycle.original.__file__).resolve(strict=True) ==
             (ROOT / "tests/rankn_triangle_autograd_v1/native.py").resolve(strict=True)
         and lifecycle.s is lifecycle.original.s
         and lifecycle.original.OPCODE == 60011,
         "same complete original modules, actual wire type and opcode")
    checked = []
    for row in contract["functions"]:
        original_raw = original_files[row["original_path"]][0]
        original = function_source(original_raw, row["original_name"], ROOT / row["original_path"])
        current = function_source(current_raw, row["current_name"], Path(__file__))
        need(identity(original) == row["original"] and identity(current) == row["current"],
             "entire original and current control function bytes")
        forward, journal = original, []
        for edit in row["edits"]:
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(set(edit) == {"before", "after", "count"} and before and after and before != after
                 and type(count) is int and count > 0 and forward.count(before) == count,
                 "exact positive complete-function edit count")
            positions, cursor = [], 0
            for index in range(count):
                position = forward.find(before, cursor)
                need(position >= 0, "complete function edit location")
                positions.append(position + index * (len(after) - len(before)))
                cursor = position + len(before)
            forward = forward.replace(before, after)
            journal.append((before, after, positions))
        need(forward == current, "all current control function bytes reconstructed")
        position_inverse = current
        for before, after, positions in reversed(journal):
            for position in reversed(positions):
                need(position_inverse[position:position + len(after)] == after, "exact inverse span")
                position_inverse = (position_inverse[:position] + before
                                    + position_inverse[position + len(after):])
        need(position_inverse == original, "complete original function position inverse")
        inverse = current
        for edit in reversed(row["edits"]):
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(inverse.count(after) == count, "whole function global inverse multiplicity")
            inverse = inverse.replace(after, before)
        need(inverse == original, "complete original function global inverse")
        checked.append(dict(original_path=row["original_path"], original=row["original"],
            current_name=row["current_name"], current=row["current"], edits=len(row["edits"]),
            complete_forward=True, complete_position_inverse=True, complete_global_inverse=True))
    for relative, saved in original_files.items():
        need(complete_read(ROOT / relative) == saved, "complete original source unchanged")
    need(complete_read(Path(__file__)) == (current_raw, current_mode)
         and complete_read(contract_path) == (contract_raw, contract_mode),
         "complete current module and derivation unchanged")
    return dict(schema="heptatorch.f32-current-protocol-controls.source-proof.v1",
        current_module=identity(current_raw), current_mode=current_mode,
        contract=identity(contract_raw), contract_mode=contract_mode,
        originals={relative: dict(**identity(saved[0]), mode=saved[1])
                   for relative, saved in original_files.items()},
        functions=checked, actual_native_executed_by_source_proof=False)


def triangle_controls(run, lifecycle):
    s = lifecycle.s
    cases = lifecycle.original.cases
    command = lifecycle.original.command
    empty = lifecycle.original.empty
    OPCODE = lifecycle.original.OPCODE
    root = run.call([s.create(cases.recipe([2, 3], "contiguous")),
                     (202, 1, 1, s.wire.reference(1))], "control:create")[0]["value"]
    valid = command(root, 1, 0)
    bad = [("unsupported-version3", (OPCODE, 3, 1, 0), 7), ("action0", (OPCODE, 1, 0, 0), 7),
           ("action3", (OPCODE, 1, 3, 0), 7),
           ("reserved40", (*valid[:5], 1, 0, 0), 7),
           ("reserved48", (*valid[:6], 1, 0), 7),
           ("reserved56", (*valid[:7], 1), 7),
           ("missing", command(0, 1, 0), 1),
           ("relative", command(s.wire.reference(1), 1, 0), 1),
           ("supported-version2-missing-handle", (OPCODE, 2, 1, 0), 1)]
    for name, request, code in bad:
        run.call([request], "control:" + name, status=code)
    run.call([valid, (OPCODE, 1, 3, s.wire.reference(1))], "control:late-error", status=7)
    run.call([(41, root)], "control:release")
    empty(run, "control:empty")
    refusals = 0
    for dtype in (1, 2, 4, 5, 6):
        row = s.fixed.source(dtype, [2, 3], [3, 1], 0, 6)
        handle = run.call([s.create(row)], f"control:dtype{dtype}:create")[0]["value"]
        run.call([command(handle, 1, 0)], f"control:dtype{dtype}:reject", status=5)
        run.call([(147, 1, 5, handle)], f"control:dtype{dtype}:release")
        empty(run, f"control:dtype{dtype}:empty")
        refusals += 1
    for rank in (0, 1, 5, 64):
        handle = run.call([s.create(s.fixed.source(0, [1] * rank, [1] * rank, 0, 1))],
                          f"control:rank{rank}:create")[0]["value"]
        run.call([command(handle, 1, 0)], f"control:rank{rank}:reject", status=2 if rank < 2 else 7)
        run.call([(147, 1, 5, handle)], f"control:rank{rank}:release")
        empty(run, f"control:rank{rank}:empty")
        refusals += 1
    return dict(protocol_refusals=len(bad), successful_prefix_rollbacks=1,
                unsupported_dtype_or_rank_refusals=refusals)


def controls(run, lifecycle):
    original, s, need = lifecycle.original, lifecycle.s, lifecycle.need
    getter, view, struct = lifecycle.getter, lifecycle.view, lifecycle.struct
    before = source_proof(lifecycle)
    inherited = triangle_controls(run, lifecycle)
    recipe = original.cases.recipe([2, 3], "contiguous", finite=True)
    root = run.call([s.create(recipe), (202, 1, 1, s.wire.reference(1))],
                    "v2-control:create")[0]["value"]
    geometry = dict(shape=[2, 2], strides=[3, 1], offset=0)
    handle = run.call([view(root, geometry)], "v2-control:successful-view")[0]["value"]
    run.call([(41, handle)], "v2-control:successful-view-release")
    bad = [
        ("217-action0", (217, 2, 0, root, 0, 0, 0, 0)),
        ("217-action4", (217, 2, 4, root, 0, 0, 0, 0)),
        ("221-action0", (221, 2, 0, root, 0, 0, 0, 0)),
        ("221-action11", (221, 2, 11, root, 0, 0, 0, 0)),
    ]
    for entry in (217, 221):
        for word in (6, 7):
            command = list(getter(entry, root))
            command[word] = 1
            bad.append((f"{entry}-reserved-{word}", tuple(command)))
        for action in (2, 3):
            for word in (4, 5):
                command = [entry, 2, action, root, 0, 0, 0, 0]
                command[word] = 1
                bad.append((f"{entry}-action{action}-argument-{word}", tuple(command)))
        bad.append((f"{entry}-keep2", (entry, 2, 1, root, 0, 2, 0, 0)))
    command = list(view(root, geometry))
    command[5] = 79
    bad.append(("view-length79", tuple(command)))
    for rank in (1, 5):
        payload = struct.pack("<10Q", rank, 2, 2, 0, 0, 3, 1, 0, 0, 0)
        bad.append((f"view-created-rank{rank}", (221, 2, 7, root, s.wire.Payload(payload), 80, 0, 0)))
    need(len(bad) == 21, "complete explicit selected-version2 protocol refusal population")
    for name, command in bad:
        run.call([command], "v2-control:" + name, status=7)
    run.call([view(root, geometry), (221, 2, 11, root, 0, 0, 0, 0)],
             "v2-control:valid-view-prefix-format-rollback", status=7)
    run.call([(41, root)], "v2-control:release-root")
    original.empty(run, "v2-control:complete-reclamation")
    need(source_proof(lifecycle) == before, "complete current-control sources unchanged")
    return dict(current_protocol_triangle_controls=inherited,
                selected_version2_protocol_refusals=len(bad),
                selected_version2_successful_view_prefix_rollbacks=1,
                original_refusal_expectations_changed=True,
                previous_version2_request_retained=True,
                previous_version2_request_expected_status=1,
                unsupported_version3_expected_status=7,
                actual_legacy_wire_requests_untranslated=True,
                complete_control_source_derivation=before)

#!/usr/bin/env python3
"""Derive the finite F32 backward(inputs) HIA/client successor; SOURCE only."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_backward_inputs_v1/reachable-blocks-v1/ordered-targets-v1/"
SCHEMA = "heptatorch.public-backward-inputs.source-input.v1"
SOURCE_SCHEMA = "heptatorch.public-backward-inputs.complete-source.v1"
SOURCE_STATUS = "PASS_COMPLETE_BACKWARD_INPUTS_SOURCE_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
NEW_UNIT = "public_backward_inputs_v1"
CHANGED_UNITS = ("scan3920v1_14", "scan3920v1_22")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
AUTHORITY = dict(actual_CPython=True, actual_HIA_compilation=False, actual_HIA_execution=False,
                 actual_Torch_execution=False, native_numeric_qualification=False,
                 full_PyTorch_qualification=False)

def need(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "relative path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and ".." not in p.parts, "normalized relative path")
    return root.joinpath(*p.parts)


def no_links(path):
    need(path.is_absolute() and ".." not in path.parts, "normalized absolute path required")
    for parent in (path, *path.parents):
        need(not parent.is_symlink(), "symlinked path")


def fields(st):
    return {name: str(getattr(st, name)) for name in STAT_FIELDS}


class Custody:
    def __init__(self):
        self.files = {}

    def read(self, path, expected=None, limit=32 << 20):
        path = Path(path)
        no_links(path)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular file required")
        need(0 <= before.st_size <= limit, "complete file exceeds fixed byte bound")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            need(fields(os.fstat(stream.fileno())) == fields(before), "file changed before open")
            raw = stream.read(limit + 1)
            after = os.fstat(stream.fileno())
        need(len(raw) == before.st_size and fields(before) == fields(after)
             == fields(path.lstat()), "file changed during whole read")
        actual = identity(raw)
        if expected is not None:
            need(type(expected) is dict and type(expected.get("bytes")) is int, "typed expected identity")
            for key in ("bytes", "sha256"):
                need(type(expected[key]) is type(actual[key]) and expected[key] == actual[key],
                     "whole file identity mismatch")
            if "blob_sha" in expected:
                need(type(expected["blob_sha"]) is str and expected["blob_sha"] == actual["blob_sha"],
                     "whole Git identity mismatch")
        fact = dict(path=str(path), identity=actual, stat=fields(after))
        need(str(path) not in self.files or same(self.files[str(path)], fact), "input custody changed")
        self.files[str(path)] = fact
        return raw

    def stable(self):
        before = dict(self.files)
        for path, fact in before.items():
            self.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        need(same(before, self.files), "complete input custody changed")


def inventory(root):
    root = Path(root)
    no_links(root)
    need(root.is_dir(), "source directory required")
    files = []
    def walk(directory):
        entries = sorted(directory.iterdir(), key=lambda p: p.name)
        for path in entries:
            st = path.lstat()
            if stat.S_ISDIR(st.st_mode):
                walk(path)
            else:
                need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "unexpected source tree node")
                files.append(path.relative_to(root).as_posix())
    walk(root)
    return sorted(files)


def whole_tree(custody, root, expected):
    need(type(expected) is dict and inventory(root) == sorted(expected), "exact source file roster")
    raw = {name: custody.read(relative(root, name), pin) for name, pin in expected.items()}
    need(inventory(root) == sorted(expected), "source roster changed during read")
    return raw


def put(path, raw, mode=0o600):
    path = Path(path)
    no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw)) == raw, "whole output write/readback")
    return dict(path=str(path), **identity(raw))


def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def put_report(path, raw):
    need(type(raw) is bytes and len(raw) <= 64 << 20, "complete SOURCE report within fixed64MiB role")
    path = Path(path)
    no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "complete SOURCE report write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw), 64 << 20) == raw, "whole SOURCE report readback")
    return dict(path=str(path), **identity(raw))


def read_all(repository, I, custody):
    need(I["schema"] == SCHEMA and same(I["authority"], AUTHORITY)
         and set(I["programs"]) == {"apply", "controls"}
         and same(I["changed_existing_units"], list(CHANGED_UNITS))
         and I["new_unit"] == NEW_UNIT, "exact finite source extension contract")
    pins = I["fixed_dependencies"]
    need(type(pins) is list and [pin["path"] for pin in pins] == sorted({pin["path"] for pin in pins})
         and type(I["file_count"]) is int and len(pins) == I["file_count"]
         and sum(pin["bytes"] for pin in pins) == I["complete_file_bytes"]
         and sum(pin["path"].endswith(".py") for pin in pins) == I["python_count"],
         "complete unique sorted fixed dependency population")
    bodies = {}
    for pin in pins:
        raw = custody.read(relative(repository, pin["path"]), pin, 1 << 20)
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
        bodies[pin["path"]] = raw
    direct = [*I["programs"].values(), I["joint"]["program"], I["joint"]["input"],
              I["none_client"]["program"], I["none_client"]["input"], I["function_packet"],
              I["final_manifest_source"], I["client_delta"], I["final_tensor"],
              I["predecessor_controls"], I["predecessor_tensor"],
              I["new_case_program"], I["original_None_case_program"], *I["new_unit_sources"].values()]
    direct += [I["reachability_repair"][key] for key in
               ("function_delta", "original_packet", "original_unit", "original_manifest")]
    expected = {pin["path"]: pin for pin in direct}
    JI = decode(bodies[I["joint"]["input"]["path"]])
    NI = decode(bodies[I["none_client"]["input"]["path"]])
    for pin in [*JI["fixed_dependencies"], *NI["files"]]:
        need(pin["path"] not in expected or same(expected[pin["path"]], pin), "no mixed fixed source identities")
        expected[pin["path"]] = pin
    need(same(pins, [expected[name] for name in sorted(expected)]),
         "exact complete union of both fixed ancestors and every new runtime dependency")
    need(same(JI["programs"]["apply"], I["joint"]["program"])
         and same(NI["programs"]["apply"], I["none_client"]["program"]),
         "complete ancestor inputs bind their own unchanged actual producers")
    return bodies, JI, NI


def bind_input(repository, input_path, input_sha256, custody):
    repository, input_path = Path(repository).absolute(), Path(input_path).absolute()
    no_links(repository)
    no_links(input_path)
    need(repository.resolve(strict=True) == repository and Path.cwd() == repository
         and input_path == relative(repository, PREFIX + "input.json"),
         "exact current repository, cwd and new input path")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__,
         "actual isolated unoptimized CPython3.12")
    raw = custody.read(input_path, limit=2 << 20)
    need(identity(raw)["sha256"] == input_sha256, "whole caller input SHA")
    I = decode(raw)
    bodies, _, _ = read_all(repository, I, custody)
    own = I["programs"]["apply"]
    need(own["path"] == PREFIX + "apply_repair.py"
         and Path(__file__).absolute() == relative(repository, own["path"])
         and bodies[own["path"]] == custody.read(Path(__file__).absolute(), own, 1 << 20),
         "complete new actual SOURCE producer, without ancestor CLI impersonation")
    return repository, I, dict(path=str(input_path), **identity(raw))


def checked_delta(raw, edits):
    result = raw
    need(type(edits) is list and edits, "complete nonempty literal derivation")
    for row in edits:
        need(set(row) == {"old", "new", "count"} and type(row["old"]) is str
             and type(row["new"]) is str and row["old"] and row["new"]
             and row["old"] != row["new"] and type(row["count"]) is int and row["count"] > 0,
             "strict nonempty literal and exact positive integer count")
        old, new = row["old"].encode(), row["new"].encode()
        need(result.count(old) == row["count"], "all declared forward literal occurrences")
        result = result.replace(old, new)
    restored = result
    for row in reversed(edits):
        old, new = row["old"].encode(), row["new"].encode()
        need(restored.count(new) == row["count"], "all declared reverse literal occurrences")
        restored = restored.replace(new, old)
    need(restored == raw, "entire literal inverse")
    return result


def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"] for target in builder.CALL.findall(raw))
               for _, raw, parsed in units)


def parsed_units(builder, source, manifest):
    rows = []
    for entry in manifest["units"]:
        raw = source[SOURCE_ROOT + entry["path"]]
        rows.append((entry, raw, builder.parse_source(raw, unit=True)))
    need(len(rows) == 53 and len({entry["name"] for entry, _, _ in rows}) == 53,
         "complete53 source units with unchanged original52 and one added module")
    return rows


def load_bound(repository, bodies, pin, name):
    return load_module(bodies[pin["path"]], relative(repository, pin["path"]), name)


def derive_units(builder, baseline, current_runtime, packet):
    originals = builder.parse_source(baseline[RUNTIME])
    final = builder.parse_source(current_runtime)
    headers = {name: body.split(b"\n", 1)[0].rsplit(b" entry(", 1)[0] + b" external()\n"
               for name, body in final["definitions"].items()}
    for entry in decode(baseline[MANIFEST])["units"]:
        parsed = builder.parse_source(baseline[SOURCE_ROOT + entry["path"]], unit=True)
        for name, body in parsed["definitions"].items():
            headers.setdefault(name, body.split(b"\n", 1)[0].rsplit(b" entry(", 1)[0] + b" external()\n")
    new_rows = packet["new_functions"]
    low_names = {"backward_inputs_error_request_v1", "backward_inputs_error_eligible_v1",
                 "backward_inputs_commit_error_v1"}
    bodies = {row["name"]: row["body"].encode() for row in new_rows}
    changes = {row["name"]: row for row in packet["changed_functions"]}
    changed_by_unit = {"scan3920v1_14": "native_targeted_grad_commit_error",
                       "scan3920v1_22": "memory_formats_previous_command"}
    result = {}
    for entry in packet["units"]:
        name = entry["name"]
        if name == NEW_UNIT:
            rows = [row for row in new_rows if row["name"] not in low_names]
            local = {row["name"] for row in rows}
            calls = set(target.decode() for row in rows for target in builder.CALL.findall(bodies[row["name"]]))
            missing = sorted(calls - local)
            need(all(target in headers for target in missing), "new unit has every complete provider ABI")
            raw = ("hia-asm.v1 hepta.hia.program.v8 " + NEW_UNIT + "\nexports("
                   + ",".join(sorted(local)) + ")\n").encode()
            raw += b"".join(headers[target] for target in missing)
            raw += b"".join(bodies[row["name"]] for row in rows)
        else:
            path = SOURCE_ROOT + "units/" + name + ".hepta"
            before = baseline[path]
            need(same(identity(before), {key: entry["before"][key] for key in ("blob_sha", "bytes", "sha256")}),
                 "complete actual original unit identity")
            parsed = builder.parse_source(before, unit=True)
            changed = changes[changed_by_unit[name]]
            old, new = changed["before_body"].encode(), changed["body"].encode()
            need(before.count(old) == 1, "exact one complete changed body in its original unit")
            raw = before.replace(old, new)
            rows = [row for row in new_rows if row["name"] in low_names] if name == "scan3920v1_14" else []
            local = set(parsed["definitions"]) | {row["name"] for row in rows}
            added = b"".join(bodies[row["name"]] for row in rows)
            calls = {target.decode() for target in builder.CALL.findall(raw + added)}
            missing = sorted(calls - local - set(parsed["imports"]))
            need(all(target in headers for target in missing), "every added unit import has complete provider ABI")
            first_name = next(iter(parsed["definitions"]))
            first_body = final["definitions"][first_name]
            need(raw.count(first_body) == 1, "whole first definition identifies the original import boundary")
            at = raw.index(first_body)
            imports = b"".join(headers[target] for target in missing)
            raw = raw[:at] + imports + raw[at:] + added
            old_exports = ("exports(" + ",".join(parsed["exports"]) + ")\n").encode()
            new_exports = ("exports(" + ",".join(sorted(set(parsed["exports"]) | {row["name"] for row in rows}))
                           + ")\n").encode()
            need(raw.count(old_exports) == 1, "one complete original export declaration")
            raw = raw.replace(old_exports, new_exports)
            inverse = raw
            if added:
                need(inverse.endswith(added), "whole appended local bodies in declared order")
                inverse = inverse[:-len(added)]
            for target in missing:
                need(inverse.count(headers[target]) == 1, "one whole added import")
                inverse = inverse.replace(headers[target], b"")
            need(inverse.count(new_exports) == 1, "one whole successor export declaration")
            inverse = inverse.replace(new_exports, old_exports)
            need(inverse.count(new) == 1, "one complete unit inverse body")
            inverse = inverse.replace(new, old)
            need(inverse == before, "every original unit byte restored, including header/import/export order")
        need(same(missing, entry["added_imports"]), "all complete derived new imports in exact sorted order")
        need(same(identity(raw), {key: entry["pin"][key] for key in ("blob_sha", "bytes", "sha256")}),
             "whole derived unit equals separately sealed v2 endpoint")
        result[SOURCE_ROOT + "units/" + name + ".hepta"] = raw
    need(set(result) == {SOURCE_ROOT + "units/" + name + ".hepta" for name in (*CHANGED_UNITS, NEW_UNIT)},
         "only two original units and one new module")
    return result


def calculate(repository, I, parent_source, parent_client, custody):
    bodies, JI, NI = read_all(repository, I, custody)
    A = types.SimpleNamespace(need=need, same=same, encode=encode, decode=decode, identity=identity,
        relative=relative, load_module=load_module, no_links=no_links, inventory=inventory,
        whole_tree=whole_tree, Custody=Custody, fields=fields, put=put)
    J = load_bound(repository, bodies, I["joint"]["program"], "backward_inputs_original_joint")
    N = load_bound(repository, bodies, I["none_client"]["program"], "backward_inputs_original_None_client")
    controls = load_bound(repository, bodies, I["programs"]["controls"], "backward_inputs_complete_SOURCE")
    packet = decode(bodies[I["function_packet"]["path"]])
    need(packet["schema"] == I["function_packet_schema"]
         and same(packet["after_runtime_counts"], I["runtime_counts"])
         and len(packet["new_functions"]) == 19 and len(packet["changed_functions"]) == 2,
         "complete finite 19-addition/two-change module-DAG-v2 packet")
    C, original, joint_client, baseline, joint_routes, old_summary, joint_ancestry = J.calculate(
        repository, JI, parent_source, parent_client, custody)
    need(len(baseline) == 70 and same(identity(baseline[RUNTIME]), packet["before_runtime"]),
         "complete unchanged joint source70 aggregate before extension")
    builder = load_module(baseline[BUILDER], relative(parent_source, BUILDER), "backward_inputs_current_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14, "all14 original native limits")
    parsed_before = builder.parse_source(baseline[RUNTIME])
    current = baseline[RUNTIME]
    for row in packet["changed_functions"]:
        before, after = row["before_body"].encode(), row["body"].encode()
        need(row["name"] in parsed_before["definitions"]
             and parsed_before["definitions"][row["name"]] == before
             and same(identity(before), row["before_identity"])
             and checked_delta(before, row["edits"]) == after
             and same(identity(after), row["identity"]) and current.count(before) == 1,
             "exact complete original body and full forward/inverse change")
        current = current.replace(before, after)
    added = b""
    for row in packet["new_functions"]:
        need(row["name"] not in parsed_before["definitions"]
             and same(identity(row["body"].encode()), row["identity"]), "complete genuinely new body")
        if row["before_name"] is not None:
            before = parsed_before["definitions"][row["before_name"]]
            need(before == row["before_body"].encode()
                 and same(identity(before), row["before_identity"])
                 and checked_delta(before, row["edits"]) == row["body"].encode(),
                 "all three retained helpers preserve every original branch except exact symbol renames")
        added += row["body"].encode()
    current += added
    need(same(identity(current), I["expected_runtime"]), "whole fixed4230 aggregate identity")
    inverse = current[:-len(added)]
    need(current.endswith(added), "all19 complete new bodies appended without invented separator bytes")
    for row in reversed(packet["changed_functions"]):
        old, new = row["before_body"].encode(), row["body"].encode()
        need(inverse.count(new) == 1, "one complete aggregate inverse replacement")
        inverse = inverse.replace(new, old)
    need(inverse == baseline[RUNTIME], "whole aggregate inverse equals original joint bytes")
    parsed_after = builder.parse_source(current)
    expected_names = list(parsed_before["definitions"]) + [row["name"] for row in packet["new_functions"]]
    need(list(parsed_after["definitions"]) == expected_names
         and same({key: parsed_after[key] for key in ("functions", "blocks", "instructions")}, I["runtime_counts"]),
         "all4230 exact definitions in original order and whole assignment counts")
    changes = {row["name"]: row for row in packet["changed_functions"]}
    for name, before in parsed_before["definitions"].items():
        need(parsed_after["signatures"][name] == parsed_before["signatures"][name]
             and parsed_after["definitions"][name] == (changes[name]["body"].encode() if name in changes else before),
             "every original4211 ABI and every unchanged complete body")
    after = dict(baseline)
    after[RUNTIME] = current
    for path, raw in derive_units(builder, baseline, current, packet).items():
        after[path] = raw
    for unit, pin in I["new_unit_sources"].items():
        need(after[SOURCE_ROOT + "units/" + unit + ".hepta"] == bodies[pin["path"]],
             "each derived whole unit equals its fixed physical input")
    manifest = copy.deepcopy(decode(baseline[MANIFEST]))
    original_manifest = copy.deepcopy(manifest)
    manifest["name"] += "-public-backward-inputs-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(current)["sha256"], **I["runtime_counts"])
    for entry in manifest["units"]:
        if entry["name"] in CHANGED_UNITS:
            need("expected_object_sha256" not in entry, "no obsolete object qualification for changed original units")
            entry["sha256"] = identity(after[SOURCE_ROOT + entry["path"]])["sha256"]
    need(manifest["units"][-1]["name"] == "owners", "unchanged support order")
    manifest["units"].insert(len(manifest["units"]) - 1, dict(name=NEW_UNIT,
        path="units/" + NEW_UNIT + ".hepta", sha256=identity(after[SOURCE_ROOT + "units/" + NEW_UNIT + ".hepta"])["sha256"]))
    after[MANIFEST] = encode(manifest)
    need(after[MANIFEST] == bodies[I["final_manifest_source"]["path"]]
         and same(identity(after[MANIFEST]), I["expected_manifest"]), "complete fixed canonical53-unit manifest")
    restored_manifest = copy.deepcopy(manifest)
    restored_manifest["name"], restored_manifest["runtime"] = original_manifest["name"], original_manifest["runtime"]
    restored_manifest["units"] = [entry for entry in restored_manifest["units"] if entry["name"] != NEW_UNIT]
    for before, restored in zip(original_manifest["units"], restored_manifest["units"]):
        if restored["name"] in CHANGED_UNITS:
            restored.clear()
            restored.update(before)
        else:
            need(same(before, restored), "all unchanged manifest records including support expectations")
    need(encode(restored_manifest) == baseline[MANIFEST], "whole original manifest inverse")
    lineage = I["reachability_repair"]
    reachability_projection = controls.repair_provenance(
        A, decode(bodies[lineage["original_packet"]["path"]]), packet,
        decode(bodies[lineage["function_delta"]["path"]]),
        bodies[lineage["original_unit"]["path"]], after[SOURCE_ROOT + "units/" + NEW_UNIT + ".hepta"],
        decode(bodies[lineage["original_manifest"]["path"]]), manifest,
        baseline[RUNTIME], current, lineage)
    changed_paths = sorted(name for name in baseline if baseline[name] != after[name])
    added_paths = sorted(set(after) - set(baseline))
    need(same(changed_paths, I["changed_joint_source_paths"])
         and same(added_paths, I["added_source_paths"]) and len(after) == 71
         and after[BUILDER] == baseline[BUILDER]
         and after[SOURCE_ROOT + "units/owners.hepta"] == baseline[SOURCE_ROOT + "units/owners.hepta"],
         "exact four changed joint files,one new file; whole builder and Owner unchanged")
    unit_rows = parsed_units(builder, after, manifest)
    need(external_calls(builder, unit_rows) == I["external_source_calls"] == 22396,
         "all actual source external calls, not physical relocation qualification")
    original_unchanged_units = sorted(entry["name"] for entry, raw, _ in unit_rows
        if SOURCE_ROOT + entry["path"] in original and raw == original[SOURCE_ROOT + entry["path"]])
    joint_unchanged_units = sorted(entry["name"] for entry, raw, _ in unit_rows
        if SOURCE_ROOT + entry["path"] in baseline and raw == baseline[SOURCE_ROOT + entry["path"]])
    future_objects = {name + ".o": C["products"][name + ".o"] for name in original_unchanged_units}
    need(len(original_unchanged_units) == 46 and len(joint_unchanged_units) == 50
         and same(future_objects, I["future_original46_objects"]),
         "future46 original object gates and50 whole unchanged joint units are separate exact domains")
    none_client, none_controls = N.derive_client14(A, custody, repository, NI)
    client = dict(none_client)
    delta = decode(bodies[I["client_delta"]["path"]])
    need(same(identity(none_client["heptatorch/_tensor.py"]),
              {key: delta["before"][key] for key in ("blob_sha", "bytes", "sha256")}),
         "complete original None client endpoint")
    client["heptatorch/_tensor.py"] = checked_delta(none_client["heptatorch/_tensor.py"], delta["edits"])
    need(client["heptatorch/_tensor.py"] == bodies[I["final_tensor"]["path"]]
         and same({name: identity(raw) for name, raw in client.items()}, I["expected_client14"]),
         "whole final client14 is derived only by declared public inputs edits")
    loader = load_bound(repository, bodies, NI["loader"], "backward_inputs_original_canonical_loader")
    old_controls = load_bound(repository, bodies, NI["programs"]["controls"], "backward_inputs_original_None_controls")
    previous_controls = load_bound(repository, bodies, I["predecessor_controls"],
                                   "backward_inputs_previous64_controls")
    client_source = controls.client_controls(A, repository, none_client, client, loader, old_controls,
                                            delta, previous_controls, bodies[I["predecessor_tensor"]["path"]])
    source_cases = load_bound(repository, bodies, I["new_case_program"], "backward_inputs_finite35_plan")
    old_cases = load_bound(repository, bodies, I["original_None_case_program"], "backward_inputs_original28_plan")
    new_plan, old_plan = source_cases.case_plan(), old_cases.case_plan()
    need(len(new_plan) == 35 and sum(step["kind"] == "backward-inputs" for row in new_plan for step in row["steps"]) == 48
         and len(old_plan) == 28 and sum(step["kind"] == "backward" for row in old_plan for step in row["steps"]) == 46,
         "new35/48 and unchanged original28/46 complete finite plans")
    custody.stable()
    return C, original, client, after, packet["changed_functions"], old_summary, dict(
        joint_source70=baseline, joint_client14=joint_client, joint_routes=joint_routes,
        joint_ancestry=joint_ancestry, original_None_source_controls=none_controls,
        current_client_source_controls=client_source, future_original46_objects=future_objects,
        complete_reachability_projection=reachability_projection,
        unchanged_joint50_units=joint_unchanged_units,
        new_case_plan=identity(encode(new_plan)), original_None_case_plan=identity(encode(old_plan)))


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, original_summary, ancestry = calculate(
        repository, I, parent_source, parent_client, custody)
    candidate, client14 = Path(candidate).absolute(), Path(client14).absolute()
    need(candidate.name == "candidate" and client14 == candidate.parent / "client14",
         "fixed separate candidate/source and final-client roots")
    baseline_path, baseline_client_path = candidate.parent / "joint-source70", candidate.parent / "joint-client14"
    actual_baseline = whole_tree(custody, baseline_path,
        {name: identity(raw) for name, raw in ancestry["joint_source70"].items()})
    actual_baseline_client = whole_tree(custody, baseline_client_path,
        {name: identity(raw) for name, raw in ancestry["joint_client14"].items()})
    need(actual_baseline == ancestry["joint_source70"] and actual_baseline_client == ancestry["joint_client14"],
         "whole separately materialized original joint source/client before any original guard")
    bodies, JI, NI = read_all(repository, I, custody)
    J = load_bound(repository, bodies, I["joint"]["program"], "backward_inputs_frozen_joint_verifier")
    baseline_report = J.verify_candidate(repository, JI, parent_source, parent_client,
                                         baseline_path, baseline_client_path, custody)
    need(baseline_report["status"] == J.SOURCE_STATUS
         and baseline_report["actual_HIA_execution"] is False
         and baseline_report["native_numeric_qualification"] is False
         and set(baseline_report["complete_original_SOURCE_controls"])
             == {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"},
         "all original five families rerun on their own complete exact original physical joint70")
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, I["expected_client14"])
    need(actual == expected and actual_client == client, "complete final source71 and public client14")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "backward_inputs_final_native_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14, "all original14 compiler limits")
    def bind(path, expected_sha=None):
        expected_pin = None if expected_sha is None else dict(bytes=Path(path).stat().st_size, sha256=expected_sha)
        return custody.read(path, expected_pin, 32 << 20)
    runtime, unit_rows, summary = builder.check_sources(decode(actual[MANIFEST]),
                                                     relative(candidate, SOURCE_ROOT.rstrip("/")), bind)
    packet = decode(bodies[I["function_packet"]["path"]])
    need(runtime == actual[RUNTIME] and summary["functions"] == 4230
         and summary["blocks"] == 43413 and summary["instructions"] == 199405
         and summary["units_planned"] == 53 and summary["complete_core_bodies_matched"] == 4230
         and summary["global_exports"] == original_summary["global_exports"] + 19
         and same(summary["module_dependencies"], packet["complete_module_dependencies"]),
         "complete53 native source units,4230 whole bodies,allABIs and exact acyclic global dependencies")
    current_owners = {name: entry["name"] for entry, _, parsed in unit_rows
                      if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(current_owners, packet["complete_function_ownership"])
         and external_calls(builder, unit_rows) == 22396,
         "every final function owner and every final external source call site")
    resolved, layers = set(), []
    while len(resolved) < len(summary["module_dependencies"]):
        ready = sorted(name for name, deps in summary["module_dependencies"].items()
                       if name not in resolved and set(deps) <= resolved)
        need(ready, "no cyclic final module import")
        layers.append(ready)
        resolved.update(ready)
    need(len(resolved) == 53 and same(layers, packet["complete_topological_layers"]), "all53 modules and34 complete DAG layers")
    parsed_before = builder.parse_source(actual_baseline[RUNTIME])
    parsed_after = builder.parse_source(runtime)
    A = types.SimpleNamespace(need=need, same=same, encode=encode, decode=decode, identity=identity,
                              relative=relative, load_module=load_module)
    controls = load_bound(repository, bodies, I["programs"]["controls"], "backward_inputs_complete_typed_SOURCE")
    hia_controls = controls.complete_hia_controls(
        A, packet, parsed_before, parsed_after, unit_rows,
        decode(bodies[I["reachability_repair"]["original_packet"]["path"]]),
        decode(bodies[I["reachability_repair"]["function_delta"]["path"]]))
    unit_facts = {}
    for entry, raw, parsed in unit_rows:
        path = SOURCE_ROOT + entry["path"]
        unit_facts[entry["name"]] = dict(identity=identity(raw),
            functions=parsed["functions"], signatures=len(parsed["signatures"]),
            blocks=parsed["blocks"], instructions=parsed["instructions"],
            imports=sorted(parsed["imports"]), exports=parsed["exports"],
            external_source_calls=external_calls(builder, [(entry, raw, parsed)]),
            whole_original_source_unchanged=path in original and original[path] == raw,
            whole_joint_source_unchanged=path in actual_baseline and actual_baseline[path] == raw)
    for record in packet["unit_stats"]:
        value = unit_facts[record["name"]]
        need(value["functions"] == record["functions"] and value["signatures"] == record["signatures"]
             and value["blocks"] == record["blocks"] and value["instructions"] == record["instructions"]
             and value["identity"]["bytes"] == record["bytes"] and len(value["imports"]) == record["imports"],
             "complete new unit counters under all original compiler capacity limits")
    need(unit_facts["scan3920v1_22"]["signatures"] == 252 < builder.LIMITS["functions"],
         "current unit22 exact252 signatures; original256 bound unchanged")
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
        producer=I["programs"]["apply"], original_joint_producer=I["joint"]["program"],
        original_joint_input=I["joint"]["input"],
        original_None_producer=I["none_client"]["program"], original_None_input=I["none_client"]["input"],
        function_packet=I["function_packet"], client_derivation=I["client_delta"],
        parent_source=str(parent_source), parent_client14=str(parent_client),
        original_joint_source70=str(baseline_path), original_joint_client14=str(baseline_client_path),
        candidate=str(candidate), client14=str(client14),
        whole_source71={name: identity(raw) for name, raw in actual.items()},
        complete_client14={name: dict(path=str(relative(client14, name)), **identity(raw))
                           for name, raw in actual_client.items()},
        complete_original_joint_SOURCE=baseline_report,
        complete_original_None_SOURCE=ancestry["original_None_source_controls"],
        complete_final_client_SOURCE=ancestry["current_client_source_controls"],
        complete_final_HIA_SOURCE=hia_controls, complete53_unit_facts=unit_facts,
        complete_reachability_projection=ancestry["complete_reachability_projection"],
        final_runtime_counts=I["runtime_counts"], source_summary=summary,
        external_source_call_sites=22396, complete4230_function_ownership=current_owners,
        complete53_module_layers=layers, original_4211_ABIs_retained=True,
        original_4209_joint_functions_byte_identical=True, changed_joint_functions=[row["name"] for row in routes],
        added_functions=[row["name"] for row in packet["new_functions"]],
        whole_source_aggregate_units_manifest_and_client_inverses=True,
        unchanged_original46_object_expectations=ancestry["future_original46_objects"],
        unchanged_joint50_units=ancestry["unchanged_joint50_units"], all14_limits=C["limits"],
        new_inputs_plan=dict(program=I["new_case_program"], cases=35, attempts=48,
                             complete_rows=ancestry["new_case_plan"]),
        retained_None_plan=dict(program=I["original_None_case_program"], cases=28, attempts=46,
                                complete_rows=ancestry["original_None_case_plan"]),
        physical_relocation_verification=False, actual_HIA_compilation=False,
        actual_HIA_execution=False, actual_Torch_execution=False,
        actual_CPython_source_execution=True, native_numeric_qualification=False,
        full_PyTorch_qualification=False, original_numeric_qualification_not_transferred=True)


def expected_output_names(I):
    baseline_names = I["original_recovered_source_paths"]
    need(type(baseline_names) is list and len(baseline_names) == 70
         and baseline_names == sorted(set(baseline_names)), "complete original70 output roster")
    final_names = sorted(baseline_names + I["added_source_paths"])
    return sorted(["REPORT.json"] + ["joint-source70/" + name for name in baseline_names]
                  + ["candidate/" + name for name in final_names]
                  + ["joint-client14/" + name for name in I["expected_client14"]]
                  + ["client14/" + name for name in I["expected_client14"]])


def read_source_report(repository, I, input_pin, parent_source, parent_client, output, custody):
    output = Path(output).absolute()
    no_links(output)
    need(output.resolve(strict=True) == output and inventory(output) == expected_output_names(I),
         "entire exact170-file stopped SOURCE output with no omitted physical baseline")
    raw = custody.read(output / "REPORT.json", limit=64 << 20)
    saved = decode(raw)
    actual = verify_candidate(repository, I, parent_source, parent_client,
                              output / "candidate", output / "client14", custody)
    need(same(saved["source"], actual) and same(saved["input"], input_pin)
         and saved["schema"] == SOURCE_SCHEMA and saved["status"] == SOURCE_STATUS,
         "complete independently recomputed original and successor SOURCE reports")
    need(set(saved) == {"schema", "status", "input", "source"},
         "exact complete source report wrapper")
    need(inventory(output) == expected_output_names(I), "whole stopped output roster remains unchanged")
    custody.stable()
    return dict(schema="heptatorch.public-backward-inputs.stopped-source.v1",
                status="PASS_COMPLETE_STOPPED_BACKWARD_INPUTS_SOURCE_ONLY",
                report=dict(path=str(output / "REPORT.json"), **identity(raw)), value=saved,
                complete_client14=actual["complete_client14"], whole_source71=actual["whole_source71"],
                actual_CPython=True, actual_HIA=False, actual_Torch=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


def run(repository, I, input_pin, parent_source, parent_client, output, custody):
    output = Path(output).absolute()
    no_links(output.parent)
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink(), "fresh external output under a canonical existing parent")
    for root in (repository, parent_source, parent_client):
        need(output != root and not output.is_relative_to(root) and not root.is_relative_to(output),
             "separate complete source and client output")
    output.mkdir(mode=0o700)
    try:
        _, _, client, source, _, _, ancestry = calculate(repository, I, parent_source, parent_client, custody)
        for label, tree in (("joint-source70", ancestry["joint_source70"]),
                            ("joint-client14", ancestry["joint_client14"]),
                            ("candidate", source), ("client14", client)):
            for name in sorted(tree):
                put(relative(output / label, name), tree[name])
        report = verify_candidate(repository, I, parent_source, parent_client,
                                  output / "candidate", output / "client14", custody)
        put_report(output / "REPORT.json", encode(dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS,
                                                      input=input_pin, source=report)))
        return read_source_report(repository, I, input_pin, parent_source, parent_client, output, custody)
    except BaseException as error:
        failure = dict(schema=SOURCE_SCHEMA, status="FAIL_PUBLIC_BACKWARD_INPUTS_SOURCE",
                       error_type=type(error).__name__, error_message=str(error), traceback=traceback.format_exc(),
                       actual_CPython=True, actual_HIA=False, actual_Torch=False,
                       native_numeric_qualification=False, full_PyTorch_qualification=False)
        try:
            put_report(output / "FAILURE.json", encode(failure))
        except BaseException as secondary:
            print("secondary SOURCE failure retention error: " + repr(secondary), file=sys.stderr)
        raise


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "source", "client", "output"):
        parser.add_argument("--" + key, required=True)
    a = parser.parse_args()
    custody = Custody()
    repository, I, input_pin = bind_input(a.repository, a.input, a.input_sha256, custody)
    parent_source, parent_client = Path(a.source).absolute(), Path(a.client).absolute()
    no_links(parent_source)
    no_links(parent_client)
    result = run(repository, I, input_pin, parent_source, parent_client, Path(a.output), custody)
    summary = dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, report=result["report"],
                   complete_source_files=71, complete_client_files=14,
                   original_complete_SOURCE_families=5, current_module_count=53,
                   original_None_source_observations=108, new_inputs_source_observations=64,
                   new_inputs_cases=35, new_inputs_backward_attempts=48,
                   preserved_None_cases=28, preserved_None_backward_attempts=46,
                   actual_CPython=True, actual_HIA=False, actual_Torch=False,
                   native_numeric_qualification=False, full_PyTorch_qualification=False)
    sys.stdout.buffer.write(encode(summary))


if __name__ == "__main__":
    main()

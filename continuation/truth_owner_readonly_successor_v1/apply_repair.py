#!/usr/bin/env python3
"""Apply the exact current support-Owner readonly successor; preserve all4211 runtime bodies."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
SOURCE_SCHEMA = "heptatorch.truth-owner.readonly.source-repair.v1"
SOURCE_STATUS = "PASS_COMPLETE_SOURCE70_TRUTH_READONLY_OWNER_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
OWNER = SOURCE_ROOT + "units/owners.hepta"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
CHANGED = (BUILDER, MANIFEST, OWNER)
AUTHORITY = dict(native_compilation=False, native79=False, Torch=False,
                 runtime_qualification=False, full_pytorch_rewrite=False)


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


def bind_input(repository, input_path, input_sha256, program_role, custody, caller_file):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated -I -B -S Python required")
    repository = Path(repository).absolute()
    no_links(repository)
    need(repository.is_dir(), "repository root")
    input_path = Path(input_path).absolute()
    raw = custody.read(input_path, limit=1 << 20)
    need(identity(raw)["sha256"] == input_sha256, "CLI input SHA256 mismatch")
    value = decode(raw)
    need(value["schema"] == "heptatorch.truth-owner.readonly.input.v1",
         "repair input schema")
    need(same(value["authority"], AUTHORITY), "source-only input authority")
    program = value["programs"][program_role]
    own_path = relative(repository, program["path"])
    need(own_path == Path(caller_file).absolute(), "exact current program path")
    custody.read(own_path, program, 1 << 20)
    for pin in value["fixed_dependencies"]:
        custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    return repository, value


def replay(before, expected, edits):
    value = before
    for edit in edits:
        old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(type(edit["count"]) is int and edit["count"] == 1 and value.count(old) == 1,
             "unique complete forward literal")
        if "offset_bytes" in edit:
            need(type(edit["offset_bytes"]) is int
                 and value.index(old) == edit["offset_bytes"], "exact original literal byte offset")
        value = value.replace(old, new)
    need(value == expected, "entire forward source matches the fixed after")
    for edit in reversed(edits):
        old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(value.count(new) == 1, "unique complete inverse literal")
        value = value.replace(new, old)
    need(value == before, "entire source inverse")


def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"]
                   for target in builder.CALL.findall(raw)) for _, raw, parsed in units)


def calculate(repository, I, parent_source, parent_client, custody):
    contract = decode(custody.read(relative(repository, I["original_contract"]["path"]),
                                  I["original_contract"], 1 << 20))
    proof = decode(custody.read(relative(repository, I["original_source_proof"]["path"]),
                               I["original_source_proof"], 1 << 20))
    need(same(contract["counts"], I["original_counts"]), "fixed4211/52/70/14/53/22154 counts")
    need(same(proof["after"], contract["after_source70"])
         and same(proof["client_after"], contract["after_client14"]), "original source proof and contract")
    need(proof["functions"] == 4211 and proof["unit_count"] == 52
         and proof["external_calls_after"] == 22154, "original complete source counters")
    parent = whole_tree(custody, parent_source, contract["after_source70"])
    client = whole_tree(custody, parent_client, contract["after_client14"])
    need(len(parent) == 70 and len(client) == 14, "entire original source70 and hardsigmoid-client14")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "fixed_truth_owner_parent_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
         and same(builder.LIMITS, contract["limits"]), "whole original builder and all14 original limits")
    old_manifest = decode(parent[MANIFEST])
    old_runtime, old_units, old_summary = builder.check_sources(
        old_manifest, relative(parent_source, SOURCE_ROOT.rstrip("/")),
        lambda path, expected=None: custody.read(path, None if expected is None else
                    dict(bytes=path.stat().st_size, sha256=expected)))
    need(old_runtime == parent[RUNTIME] and same(old_summary, proof["source_summary"]),
         "entire current4211 source summary")
    old_owner_map = {name: entry["name"] for entry, _, parsed in old_units
                     if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(old_owner_map, proof["ownership"]) and external_calls(builder, old_units) == 22154,
         "all4211 whole original owners and every22154 external callsite")
    derivation = decode(custody.read(relative(repository, I["complete_derivation"]["path"]),
                                    I["complete_derivation"], 1 << 20))
    need(derivation["schema"] == "heptatorch.truth-owner.complete-support-derivation.v1",
         "whole support derivation")
    original_owner = custody.read(relative(repository, I["original_owner"]["path"]),
                                 I["original_owner"], 1 << 20)
    need(original_owner == parent[OWNER], "complete current support Owner")
    changed = dict(parent)
    for source_name, after_pin in I["after_files"].items():
        need(source_name in CHANGED, "only three fixed changed source names")
        changed[source_name] = custody.read(relative(repository, after_pin["path"]), after_pin, 1 << 20)
    need(list(I["after_files"]) == list(CHANGED), "exact three ordered after pins")
    owner_route = derivation["owner_route"]
    need(same(owner_route["before"], I["original_owner"])
         and same(owner_route["after"], I["after_files"][OWNER]), "complete Owner route endpoints")
    replay(parent[OWNER], changed[OWNER], owner_route["edits"])
    before_owner = builder.parse_source(parent[OWNER], unit=True)
    after_owner = builder.parse_source(changed[OWNER], unit=True)
    need(list(before_owner["definitions"]) == list(after_owner["definitions"])
         and len(after_owner["definitions"]) == 10, "ten unchanged support declaration names/order")
    need(before_owner["exports"] == after_owner["exports"], "same whole exported Owner API")
    added = set(after_owner["imports"]) - set(before_owner["imports"])
    need(added == {"so_slot_lookup", "dptr"}
         and set(before_owner["imports"]) <= set(after_owner["imports"]), "only two new original read helpers")
    for name, sig in before_owner["signatures"].items():
        need(after_owner["signatures"][name] == sig, "all existing support signatures retained")
    need([name for name in before_owner["definitions"]
          if before_owner["definitions"][name] != after_owner["definitions"][name]] == ["step_impl"],
         "only whole step_impl changes")
    need((before_owner["blocks"], before_owner["instructions"]) == (69, 222)
         and (after_owner["blocks"], after_owner["instructions"]) == (82, 405),
         "exact support13 blocks183 instructions")
    need(len(builder.CALL.findall(parent[OWNER])) == 44
         and len(builder.CALL.findall(changed[OWNER])) == 66, "exact original44 and current66 support calls")

    inherited = derivation["inherited_readonly_region"]
    inherited_owner = custody.read(relative(repository, inherited["ancestor"]["path"]),
                                  inherited["ancestor"], 1 << 20)
    region = inherited["complete_source"].encode("ascii")
    need(same(identity(region), inherited["identity"])
         and inherited_owner.count(region) == 1
         and inherited_owner.index(region) == inherited["offset_bytes"],
         "complete actual predecessor thirteen-block region")
    extension = inherited["descriptor_extension"]
    before, after = extension["before"].encode("ascii"), extension["after"].encode("ascii")
    need(region.count(before) == 1, "one descriptor extension in inherited complete blocks")
    new_region = region.replace(before, after)
    need(new_region.count(after) == 1 and new_region.replace(after, before) == region
         and changed[OWNER].count(new_region) == 1
         and same(identity(new_region), inherited["after_region_identity"]),
         "whole inherited classifier forward/inverse")

    builder_route = derivation["builder_route"]
    need(same(builder_route["after"], I["after_files"][BUILDER])
         and identity(parent[BUILDER]) == {k: builder_route["before"][k]
                                          for k in ("blob_sha", "bytes", "sha256")},
         "complete builder route endpoints")
    replay(parent[BUILDER], changed[BUILDER], builder_route["edits"])
    need(builder_route["edits"] == [dict(before=identity(parent[OWNER])["sha256"],
                                        after=identity(changed[OWNER])["sha256"], count=1)],
         "only original SUPPORT.owners fixed identity changes")
    manifest = copy.deepcopy(old_manifest)
    need("expected_native_sha256" not in manifest, "original manifest had no native image expectation")
    manifest["name"] += "-truth-readonly-owner-v1"
    old_object = None
    for entry in manifest["units"]:
        if entry["name"] == "owners":
            old_object = entry.pop("expected_object_sha256")
            need(old_object == "f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727",
                 "complete original support object expectation retained as ancestry")
            entry["sha256"] = identity(changed[OWNER])["sha256"]
    need(old_object is not None and encode(manifest) == changed[MANIFEST],
         "whole exact after manifest")
    restored = copy.deepcopy(manifest)
    restored["name"] = old_manifest["name"]
    for before_entry, entry in zip(old_manifest["units"], restored["units"]):
        if entry["name"] == "owners":
            entry.clear()
            entry.update(before_entry)
        else:
            need(same(entry, before_entry), "every other51 complete original unit record unchanged")
    need(same(restored, old_manifest) and encode(restored) == parent[MANIFEST],
         "complete canonical manifest inverse")
    need(same(manifest["runtime"], old_manifest["runtime"])
         and changed[RUNTIME] == parent[RUNTIME], "all4211 aggregate bodies and counts unchanged")
    need([name for name in parent if parent[name] != changed[name]] == list(CHANGED),
         "only Owner support/build pin/manifest change")
    custody.stable()
    return contract, parent, client, changed, owner_route["edits"], old_summary, old_object


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, old_summary, old_object = calculate(
        repository, I, parent_source, parent_client, custody)
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, C["after_client14"])
    need(actual == expected and actual_client == client, "exact complete candidate and original hardsigmoid-client14")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "fixed_truth_owner_candidate_builder")
    need(same(builder.LIMITS, C["limits"]), "all14 original bounds unchanged")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == original[RUNTIME] and same(summary, old_summary),
         "whole candidate4211 aggregate/52unit dependency graph/export summary unchanged")
    calls = external_calls(builder, units)
    need(calls == I["expected_external_calls"] == 22176, "every22176 actual external source callsite")
    model_pin = I["programs"]["source_controls"]
    model_raw = custody.read(relative(repository, model_pin["path"]), model_pin, 1 << 20)
    controls = load_module(model_raw, relative(repository, model_pin["path"]), "current_truth_owner_source_controls")
    context = types.SimpleNamespace(need=need, same=same, decode=decode, encode=encode,
                                    identity=identity, relative=relative, load_module=load_module)
    complete_controls = controls.run(context, I, repository, custody, original, actual, builder)
    need(complete_controls["schema"] == "heptatorch.truth-owner.readonly.source-controls.v1"
         and complete_controls["status"] ==
             "PASS_EXACT_READONLY_HIA_BLOCKS_AND_OWNER_BOUNDARIES_SOURCE_ONLY"
         and complete_controls["source_control_total"] == 400
         and len(complete_controls["original_138"]) == 138
         and len(complete_controls["current_254"]) == 254
         and len(complete_controls["final_predicate_refusals"]) == 8,
         "complete actual400 SOURCE controls")
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
                parent_source=str(parent_source), parent_client14=str(parent_client),
                candidate=str(candidate), client14=str(client14), routes=routes,
                after_source70={name: identity(raw) for name, raw in actual.items()},
                after_client14={name: identity(raw) for name, raw in actual_client.items()},
                original_counts=C["counts"], summary=summary, all14_limits=C["limits"],
                unchanged_functions=4211, changed_source_files=list(CHANGED),
                changed_owner_units=["owners"], added_functions=0, added_calls=22,
                external_calls=calls, support_blocks_delta=13, support_instructions_delta=183,
                original_native_expectation_not_transferred=True,
                original_owner_object_expectation=old_object,
                original_manifest_image_expectation_present=False,
                unchanged_other51_unit_sources=True,
                whole_support_builder_and_manifest_inverse=True,
                all_original_Source70_and_client14_read=True,
                complete_readonly_owner_source=complete_controls,
                hardsigmoid_client14_is_not_the_separate_truth79_client=True,
                original_truth79_failure_not_claimed_closed=True,
                actual_HIA_compilation=False, actual_native79=False, actual_Torch=False)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "source", "client", "output"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    custody = Custody()
    repository, I = bind_input(a.repository, a.input, a.input_sha256, "apply", custody, __file__)
    parent_source, parent_client = Path(a.source).absolute(), Path(a.client).absolute()
    output = Path(a.output).absolute()
    no_links(output.parent)
    need(not output.exists() and not output.is_symlink(), "fresh output required")
    for root in (repository, parent_source, parent_client):
        need(output != root and output not in root.parents and root not in output.parents,
             "separate output root")
    C, _, client, expected, _, _, _ = calculate(repository, I, parent_source, parent_client, custody)
    output.mkdir(mode=0o700, parents=True)
    candidate, client14 = output / "candidate", output / "client14"
    for name, raw in expected.items():
        put(relative(candidate, name), raw)
    for name, raw in client.items():
        put(relative(client14, name), raw)
    report = verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody)
    custody.stable()
    report["complete_input_custody"] = custody.files
    report["all_input_bytes_and_nine_fields_unchanged"] = True
    report_pin = put(output / "REPORT.json", encode(report))
    print(json.dumps(dict(status=report["status"], report=report_pin, authority=AUTHORITY),
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

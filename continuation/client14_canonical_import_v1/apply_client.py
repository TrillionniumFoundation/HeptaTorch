#!/usr/bin/env python3
"""Derive three exact public transport insertions over the complete original client14."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
ROUTES_PIN = {
    "path": "continuation/client14_canonical_import_v1/routes.json",
    "blob_sha": "99eb9110b315b9e341be8866481c15a8ab853661",
    "bytes": 19674,
    "sha256": "f65dfdb03761ce126a06d1fb3ea4c3227f0b71ab44897fdd7a25b569a3fb9feb"
}
CONTROLS_PIN = {
    "path": "continuation/client14_canonical_import_v1/source_controls.py",
    "blob_sha": "23b4d3f74af733b532ef3af165b53b3fb39f3a9d",
    "bytes": 23993,
    "sha256": "5b72f8db46bc8dd4f3c6c58e0021bb0b83f27e894023f1b3aac5ac58427f442c"
}
AUTHORITY = dict(actual_HIA_execution=False, Torch_executed=False,
                 runtime_qualification=False, full_PyTorch_rewrite=False)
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



def derive_client14(repository, original14, custody):
    """Return exact final14 bytes and complete SOURCE routing evidence."""
    repository = Path(repository).absolute()
    no_links(repository)
    need(repository.is_dir(), "repository root")
    raw = custody.read(relative(repository, ROUTES_PIN["path"]), ROUTES_PIN, 1 << 20)
    plan = decode(raw)
    need(plan["schema"] == "heptatorch.i64-public-client.complete-literal-delta.v1",
         "fixed complete client delta schema")
    contract_pin, index_pin = plan["original_contract"], plan["original_index"]
    contract = decode(custody.read(relative(repository, contract_pin["path"]), contract_pin, 1 << 20))
    index = decode(custody.read(relative(repository, index_pin["path"]), index_pin, 1 << 20))
    expected_before, expected_after = plan["original_client14"], plan["final_client14"]
    need(type(original14) is dict and set(original14) == set(expected_before)
         == set(expected_after) == set(contract["after_client14"]) and len(original14) == 14,
         "complete exact original/final client14 roster")
    original_carriers = {}
    for pin in index["whole_original_files"]:
        if "/client14/" in pin["path"]:
            name = pin["path"].split("/client14/", 1)[1]
            need(name not in original_carriers, "unique complete client carrier")
            original_carriers[name] = pin
    need(set(original_carriers) == set(original14), "all14 original recovery carriers")
    for name, value in original14.items():
        need(type(value) is bytes and identity(value) == expected_before[name], "original14 complete byte identity")
        for key in ("bytes", "sha256"):
            need(type(contract["after_client14"][name][key]) is type(expected_before[name][key])
                 and contract["after_client14"][name][key] == expected_before[name][key],
                 "original client14 matches full current4211 contract")
        pin = original_carriers[name]
        need(custody.read(relative(repository, pin["path"]), pin, 1 << 20) == value,
             "complete original recovery carrier equals caller bytes")
    final14, complete = dict(original14), []
    need(len(plan["files"]) == 3 and len({row["path"] for row in plan["files"]}) == 3,
         "exact three unique client file changes")
    edits_count = 0
    for row in plan["files"]:
        name = row["path"]
        need(name in original14, "existing original client file")
        before = custody.read(relative(repository, row["before"]["path"]), row["before"], 1 << 20)
        after = custody.read(relative(repository, row["after"]["path"]), row["after"], 1 << 20)
        need(before == original14[name] and identity(after) == expected_after[name],
             "complete original and expected final carrier identities")
        current = before
        edits = row["literal_edits"]
        need(type(edits) is list and edits, "explicit literal insertions")
        for edit in edits:
            need(type(edit) is dict and set(edit) == {"before", "after"}
                 and type(edit["before"]) is str and type(edit["after"]) is str,
                 "complete literal insertion schema")
            old, new = edit["before"].encode(), edit["after"].encode()
            need(old and new and current.count(old) == 1 and len(new) > len(old),
                 "unique bounded whole insertion site")
            # Every change is an insertion at an existing exact byte sequence.
            need(new.count(old) == 1 and (new.startswith(old) or new.endswith(old)),
                 "entire old byte anchor retained without modification")
            current = current.replace(old, new, 1)
            edits_count += 1
        need(current == after, "entire forward client file equals complete final carrier")
        inverse = after
        for edit in reversed(edits):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(new) == 1, "unique complete inverse insertion")
            inverse = inverse.replace(new, old, 1)
        need(inverse == before, "entire final-to-original client inverse")
        final14[name] = after
        complete.append(dict(path=name, before=row["before"], after=row["after"],
                             literal_edits=edits, whole_forward_equal=True, whole_inverse_equal=True))
    need(edits_count == 5 and {name for name in original14 if original14[name] != final14[name]}
         == {row["path"] for row in plan["files"]}, "exact5 insertions in3 old files")
    need({name: identity(value) for name, value in final14.items()} == expected_after,
         "entire complete final14 manifest")
    controls = load_module(custody.read(relative(repository, CONTROLS_PIN["path"]), CONTROLS_PIN, 1 << 20),
                           relative(repository, CONTROLS_PIN["path"]), "fixed_i64_public_source_controls")
    result = controls.verify_public_routes(original14, final14)
    need(result["status"] == "PASS_PUBLIC_I64_PROTOCOL_ROUTE_SOURCE_CONTROLS"
         and result["actual_HIA_execution"] is False and result["Torch_executed"] is False
         and result["all7_targeted_mutations_rejected"] is True,
         "actual finite whole-import SOURCE routing controls")
    custody.stable()
    return final14, dict(schema="heptatorch.i64-public-client.complete-derivation.v1",
                        status="PASS_EXACT_CLIENT14_PUBLIC_I64_SOURCE",
                        routes_source=ROUTES_PIN, original_index=index_pin,
                        original_contract=contract_pin, files=complete,
                        original_client14=expected_before, final_client14=expected_after,
                        operations=plan["operations"], changed_files=3, unchanged_files=11,
                        literal_insertions=5, existing_code_full_byte_preservation=True,
                        source_controls=result, authority=AUTHORITY,
                        exact_Torch_error_messages_qualified=False,
                        native_numeric_qualification=False)

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "client", "output"):
        ap.add_argument("--" + key, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated -I -S -B Python required")
    repository = Path(args.repository).absolute()
    parent_client, output = Path(args.client).absolute(), Path(args.output).absolute()
    no_links(repository)
    no_links(parent_client)
    no_links(output.parent)
    custody = Custody()
    input_path = Path(args.input).absolute()
    raw = custody.read(input_path, limit=1 << 20)
    need(identity(raw)["sha256"] == args.input_sha256, "complete CLI input SHA256")
    value = decode(raw)
    need(value["schema"] == "heptatorch.i64-public-client.input.v1"
         and same(value["authority"], AUTHORITY), "exact source input contract")
    self_pin = value["programs"]["apply"]
    need(relative(repository, self_pin["path"]) == Path(__file__).absolute(), "exact apply entry path")
    custody.read(Path(__file__).absolute(), self_pin, 1 << 20)
    need(same(value["routes"], ROUTES_PIN) and same(value["programs"]["source_controls"], CONTROLS_PIN),
         "fixed derivation and SOURCE control program pins")
    for pin in value["fixed_dependencies"]:
        custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    plan = decode(custody.read(relative(repository, ROUTES_PIN["path"]), ROUTES_PIN, 1 << 20))
    original14 = whole_tree(custody, parent_client, plan["original_client14"])
    final14, report = derive_client14(repository, original14, custody)
    need(not output.exists() and not output.is_symlink(), "fresh complete output")
    for root in (repository, parent_client):
        need(output != root and output not in root.parents and root not in output.parents,
             "source inputs and output occupy separate roots")
    output.mkdir(parents=True, mode=0o700)
    destination = output / "client14"
    for name, source in final14.items():
        put(relative(destination, name), source)
    checked = whole_tree(custody, destination, plan["final_client14"])
    need(checked == final14, "entire emitted client14 bytes reread")
    custody.stable()
    report.update(input=identity(raw), original_client_directory=str(parent_client),
                  final_client_directory=str(destination), all14_output_bytes_reread=True,
                  complete_input_custody=custody.files, all_input_bytes_and_nine_fields_unchanged=True)
    pin = put(output / "REPORT.json", encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, authority=AUTHORITY), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

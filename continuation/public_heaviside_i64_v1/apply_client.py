#!/usr/bin/env python3
"""Whole-file public I64 Heaviside client successor and finite CPython SOURCE."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_heaviside_i64_v1/"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
REPORT_LIMIT = 64 << 20
QUALIFICATION = dict(actual_Torch=False, actual_HIA=False,
                     native_numeric_qualification=False,
                     full_PyTorch_qualification=False,
                     HIA_source_changed=False, default_main800_changed=False,
                     optional_profile_baseline14_changed=False)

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



def json_report(path, value):
    raw = encode(value)
    need(len(raw) <= REPORT_LIMIT, "complete public Heaviside report bound")
    path = Path(path)
    no_links(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "whole report write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw), REPORT_LIMIT) == raw, "whole report readback")
    return dict(path=str(path), **identity(raw))


def normalized(value):
    path = Path(os.path.abspath(value))
    no_links(path)
    return path


def pin_identity(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
         "complete fixed relative-path pin")
    need(type(pin["bytes"]) is int and pin["bytes"] >= 0
         and type(pin["blob_sha"]) is str and re.fullmatch("[0-9a-f]{40}", pin["blob_sha"])
         and type(pin["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", pin["sha256"]),
         "exact integer bytes and complete hashes")
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def bind_inputs(repository, input_path, input_sha256, custody):
    root, input_path = normalized(repository), normalized(input_path)
    need(root.is_dir() and input_path == root / PREFIX / "input.json",
         "exact public Heaviside repository and input path")
    need(type(input_sha256) is str and re.fullmatch("[0-9a-f]{64}", input_sha256),
         "explicit fixed input SHA-256")
    raw = custody.read(input_path, limit=1 << 20)
    need(identity(raw)["sha256"] == input_sha256, "whole input SHA-256")
    I = decode(raw)
    need(I["schema"] == "heptatorch.public-heaviside-i64.input.v1"
         and same(I["qualification"], QUALIFICATION)
         and I["source_control_count"] == 19 and I["changed_file_count"] == 3
         and I["unchanged_file_count"] == 11 and I["added_bytes"] == 789,
         "finite public Heaviside client-only scope")
    rows = I["files"]
    need(type(rows) is list and [row["path"] for row in rows]
         == sorted({row["path"] for row in rows})
         and I["file_count"] == len(rows)
         and I["python_count"] == sum(row["path"].endswith(".py") for row in rows)
         and I["full_file_bytes"] == sum(row["bytes"] for row in rows),
         "complete sorted dependency census")
    bodies = {}
    for row in rows:
        pin_identity(row)
        body = custody.read(relative(root, row["path"]), row)
        bodies[row["path"]] = body
        if row["path"].endswith(".py"):
            compile(body, str(root / row["path"]), "exec", dont_inherit=True, optimize=0)
    own = I["programs"]["apply"]
    need(own["path"] == PREFIX + "apply_client.py"
         and normalized(__file__) == root / own["path"]
         and same(identity(bodies[own["path"]]), pin_identity(own)),
         "actual complete public Heaviside producer")
    for row in (list(I["programs"].values()) + list(I["fixed"].values())
                + list(I["before_sources"].values()) + list(I["after_sources"].values())
                + I["official_sources"]):
        need(row["path"] in bodies and same(identity(bodies[row["path"]]), pin_identity(row)),
             "every role belongs to the complete fixed dependency set")
    return root, I, dict(path=str(input_path), **identity(raw)), bodies


def derive_client14(repository, I, custody, bodies):
    D = decode(bodies[I["fixed"]["delta"]["path"]])
    K = decode(bodies[I["fixed"]["contract"]["path"]])
    need(D["schema"] == "heptatorch.public-heaviside-i64.complete-client-delta.v1"
         and same(D["before_client14"], I["before_client14"])
         and same(D["after_client14"], I["after_client14"])
         and same(D["before_sources"], I["before_sources"])
         and same(D["after_sources"], I["after_sources"])
         and same(D["source_controls"], I["programs"]["controls"]),
         "complete fourteen-file predecessor and successor contracts")
    need(len(D["routes"]) == 3 and len(D["changed_files"]) == 3
         and len(D["unchanged_files"]) == 11
         and D["added_bytes"] == 789 and D["HIA_source_changed"] is False
         and D["default_main800_changed"] is False
         and D["baseline_optional_profile14_changed"] is False,
         "only the three explicit public API files change")
    before = {name: bodies[row["path"]] for name, row in I["before_sources"].items()}
    after = {name: bodies[row["path"]] for name, row in I["after_sources"].items()}
    need(len(before) == len(after) == 14 and set(before) == set(after)
         and {name: identity(raw) for name, raw in before.items()} == I["before_client14"]
         and {name: identity(raw) for name, raw in after.items()} == I["after_client14"],
         "all fourteen entire original and final client files")
    observed = dict(before)
    for row in D["routes"]:
        name = row["path"]
        need(same(row["before"], I["before_sources"][name])
             and same(row["after"], I["after_sources"][name])
             and len(row["replacements"]) == 1,
             "one complete literal insertion per changed file")
        changed = observed[name]
        for edit in row["replacements"]:
            left, right = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1
                 and left and right and left != right and changed.count(left) == 1
                 and changed.count(right) == 0, "unique nonempty whole insertion")
            changed = changed.replace(left, right, 1)
        need(changed == after[name], "complete forward client bytes")
        inverse = changed
        for edit in reversed(row["replacements"]):
            left, right = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(right) == 1, "unique complete inverse insertion")
            inverse = inverse.replace(right, left, 1)
        need(inverse == before[name], "entire original file restored by inverse")
        observed[name] = changed
    changed_names = sorted(name for name in before if before[name] != after[name])
    need(observed == after and changed_names == sorted(D["changed_files"])
         and changed_names == ["heptatorch/__init__.py", "heptatorch/_functional_binary.py",
                               "heptatorch/_tensor.py"]
         and sorted(set(before) - set(changed_names)) == D["unchanged_files"]
         and sum(map(len, before.values())) == D["before_complete_bytes"] == 285643
         and sum(map(len, after.values())) == D["after_complete_bytes"] == 286432,
         "whole three-file forward/inverse and eleven unchanged files")
    need(K["schema"] == "heptatorch.public-heaviside-i64.fixed-source-contract.v1"
         and K["upstream"]["commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and len(K["upstream"]["complete_files"]) == 5
         and K["reference_versions"]["complete_source_equivalence_claimed"] is False,
         "fixed official source evidence; no source/wheel identity promotion")
    need([row["carrier"] for row in K["upstream"]["complete_files"]]
         == I["official_sources"], "all five whole official source carriers")
    method = K["unchanged_i64_binary_body"].encode()
    need(method and before["heptatorch/_tensor.py"].count(method) == 1
         and after["heptatorch/_tensor.py"].count(method) == 1,
         "entire existing _i64_binary is unchanged")
    need(K["HIA"]["operation"] == dict(opcode=150, version=1, action=7,
         reserved_words=[0, 0, 0], inputs="same-session untracked I64 Tensor handles"),
         "unchanged native Heaviside action contract")
    for role in ("command", "combine"):
        pin = K["HIA"][role]
        need(same(pin, I["fixed"]["hia_" + role])
             and same(identity(bodies[pin["path"]]), pin_identity(pin)),
             "complete native action source proof")
    return before, after, D, K


def calculate(repository, I, input_pin, custody, output, bodies):
    before, after, D, K = derive_client14(repository, I, custody, bodies)
    client_root = output / "client14"
    physical = whole_tree(custody, client_root, I["after_client14"])
    need(physical == after, "all emitted client files equal the independent whole derivation")
    Cpin, Lpin = I["programs"]["controls"], I["programs"]["importer"]
    C = load_module(bodies[Cpin["path"]], repository / Cpin["path"], "_public_heaviside_source_controls")
    L = load_module(bodies[Lpin["path"]], repository / Lpin["path"], "_public_heaviside_canonical_importer")
    controls = C.run(types.SimpleNamespace(need=need), L, before, after, client_root)
    need(controls["status"] == "PASS_COMPLETE_PUBLIC_HEAVISIDE_SOURCE_ONLY"
         and controls["total"] == 19 and controls["actual_CPython"] is True
         and controls["actual_Torch_executed"] is False
         and controls["actual_HIA_executed"] is False,
         "all nineteen actual CPython call-boundary controls")
    custody.stable()
    paths = [str(repository / row["path"]) for row in I["files"]] + [input_pin["path"]]
    paths += [str(client_root / name) for name in I["after_client14"]]
    facts = {path: custody.files[path] for path in sorted(set(paths))}
    return dict(schema="heptatorch.public-heaviside-i64.source-report.v1",
        status="PASS_COMPLETE_PUBLIC_HEAVISIDE_CLIENT_SOURCE_ONLY",
        input=input_pin, client_root=str(client_root),
        complete_client14={name: dict(path=str(client_root / name), **identity(raw))
                           for name, raw in after.items()},
        complete_before_client14=I["before_client14"], complete_delta=I["fixed"]["delta"],
        complete_contract=I["fixed"]["contract"], source_controls=controls,
        changed_files=D["changed_files"], unchanged_files=D["unchanged_files"], added_bytes=789,
        supported_scope=D["scope"], complete_input_and_output_facts=facts,
        actual_CPython=True, qualification=QUALIFICATION)


def read_source(repository, I, input_pin, custody, output, bodies):
    output = normalized(output)
    expected = calculate(repository, I, input_pin, custody, output, bodies)
    raw = custody.read(output / "REPORT.json", limit=REPORT_LIMIT)
    need(raw == encode(expected), "complete saved SOURCE report equals fresh calculation")
    need(inventory(output) == sorted(["client14/" + name for name in I["after_client14"]]
                                    + ["REPORT.json"]), "exact complete fifteen-file SOURCE output")
    return dict(path=str(output / "REPORT.json"), **identity(raw), value=expected)


def run_source(repository, I, input_pin, custody, output, bodies):
    output = normalized(output)
    need(not output.exists() and not output.is_symlink()
         and repository != output and repository not in output.parents
         and output not in repository.parents, "fresh SOURCE output outside the repository")
    output.mkdir(mode=0o700, parents=True)
    try:
        _, after, _, _ = derive_client14(repository, I, custody, bodies)
        for name, raw in after.items():
            put(output / "client14" / name, raw)
        report = calculate(repository, I, input_pin, custody, output, bodies)
        json_report(output / "REPORT.json", report)
        fresh = Custody()
        root, checked, pin, complete = bind_inputs(repository, input_pin["path"],
                                                  input_pin["sha256"], fresh)
        result = read_source(root, checked, pin, fresh, output, complete)
        need(same(result["value"], report), "complete independent stopped SOURCE readback")
        return result
    except BaseException as error:
        json_report(output / "FAILURE.json", dict(
            schema="heptatorch.public-heaviside-i64.source-failure.v1",
            status="FAIL_COMPLETE_SOURCE_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error),
                       traceback=traceback.format_exc()),
            qualification=QUALIFICATION))
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "read"), default="run")
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__,
         "actual CPython3.12 -I -S -B without optimization")
    custody = Custody()
    root, I, pin, bodies = bind_inputs(args.repository, args.input, args.input_sha256, custody)
    need(Path.cwd() == root, "actual fixed checkout working directory")
    result = (run_source if args.mode == "run" else read_source)(
        root, I, pin, custody, normalized(args.output), bodies)
    print(json.dumps(dict(status=result["value"]["status"],
        report={key: result[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        source_controls=19, client_files=14, qualification=QUALIFICATION),
        sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

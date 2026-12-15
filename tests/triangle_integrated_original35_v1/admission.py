"""Explicit integrated2322 admission; historical expected observations stay fixed."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import types

SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
IMAGE = "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d"
ANCESTOR = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FUNCTIONS, UNITS = 2322, 42


def need(ok, rule):
    if not ok:
        raise ValueError(rule)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path)
    need(not path.is_symlink(), "ordinary input, not a symlink")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(stat.S_ISREG(before.st_mode) and fields(before) == fields(after), "stable complete ordinary input")
    need(expected is None or sha(raw) == expected, "exact input SHA: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def edited(raw, edits, *, allowed_functions=None):
    """Keep every replacement and prove a byte-exact inverse of the whole file."""
    derived, rows = raw, []
    for before, after, count, reason in edits:
        need(before != after and derived.count(before) == count and after not in derived,
             "bounded complete admission edit: " + reason)
        derived = derived.replace(before, after)
        rows.append(dict(reason=reason, occurrences=count, before=identity(before), after=identity(after)))
    inverse = derived
    for before, after, count, reason in reversed(edits):
        need(inverse.count(after) == count, "bounded inverse: " + reason)
        inverse = inverse.replace(after, before)
    need(inverse == raw, "entire original source must be recovered")
    proof = dict(original=identity(raw), derived=identity(derived), complete_original_inverse=True,
                 original_modified=False, comparison_or_expected_value_edits=[], edits=rows)
    if allowed_functions is not None:
        def bodies(data):
            return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(data).body
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        old, new = bodies(raw), bodies(derived)
        need(set(old) == set(new), "whole original class and function census")
        changed = {name for name in old if old[name] != new[name]}
        need(changed == set(allowed_functions), "only enumerated admission definitions may differ")
        proof.update(changed_admission_definitions=sorted(changed),
                     unchanged_definitions=sorted(set(old) - changed))
    return derived, proof


def function_span(raw, name):
    lines = raw.splitlines(keepends=True)
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one original function: " + name)
    n = nodes[0]
    return b"".join(lines[n.lineno - 1:n.end_lineno])


def split_hia(raw, count):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    need(len(matches) == count, "complete exact function count")
    pieces = {}
    for i, match in enumerate(matches):
        name = match[1].decode()
        need(name not in pieces, "unique complete HIA function")
        pieces[name] = raw[match.start():matches[i + 1].start() if i + 1 < len(matches) else len(raw)]
        need(pieces[name].endswith(b"end\n"), "complete function boundary")
    header = raw[:matches[0].start()]
    need(header + b"".join(pieces.values()) == raw, "whole source coverage")
    return header, pieces


class Profile:
    SOURCE, IMAGE, FUNCTIONS, UNITS = SOURCE, IMAGE, FUNCTIONS, UNITS

    def __init__(self, config_path):
        self.config_path = Path(config_path).resolve(strict=True)
        self.config_raw = read(self.config_path)
        self.config = json.loads(self.config_raw)
        need(self.config["schema"] == "heptatorch.integrated2322.original35-admission-config.v1",
             "explicit sibling-image admission configuration")
        self.repository = Path(self.config["original_repository"]).resolve(strict=True)
        self.build_directory = Path(self.config["build_directory"]).resolve(strict=True)
        self.producer_evidence = []

    def retain(self, name, raw):
        path = Path(self.config["derivations_directory"]) / name
        if path.exists():
            need(read(path) == raw, "unchanged deterministic derived producer")
        else:
            with path.open("xb") as stream:
                stream.write(raw)
        self.producer_evidence.append((path, identity(raw)))

    def bind_producers(self, bind):
        need(bind(self.config_path) == self.config_raw, "unchanged complete admission configuration")
        for path, expected in self.config["producers"].items():
            need(identity(bind(Path(path), expected["sha256"])) == expected, "complete fixed admission producer")
        for path, expected in self.producer_evidence:
            need(identity(bind(path, expected["sha256"])) == expected, "complete executed derivation")

    def admit_build(self, directory, bind, expected=None):
        need(Path(directory).resolve(strict=True) == self.build_directory, "explicit same integrated2322 cold image")
        self.bind_producers(bind)
        pin = self.config["complete_build_recheck"]
        raw = bind(Path(pin["path"]), pin["sha256"])
        need(len(raw) == pin["bytes"], "complete fresh build recheck receipt")
        proof = json.loads(raw)
        need(proof["status"] == "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"
             and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
             and proof["complete_files_rechecked"] == 351 and proof["complete_reports_rechecked"] == 9
             and proof["counts"]["native_products"] == 266 and proof["counts"]["native_processes"] == 86
             and proof["source_inverse_regenerated"] is True and proof["native_executed"] is False,
             "complete independently regenerated paired-build admission")
        for path, entry in proof["inputs"].items():
            need(identity(bind(Path(path), entry["sha256"])) == entry,
                 "every complete paired-build input is unchanged now: " + path)
        need(set(proof["reports"]) <= set(proof["inputs"]), "all original report bytes are included")
        for path, entry in proof["reports"].items():
            need(proof["inputs"][path] == entry, "exact original report binding")
        built = json.loads(bind(self.build_directory / "build.json", expected))
        need(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["functions"] == FUNCTIONS
             and built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
             and len(built["units"]) == UNITS and len(built["processes"]) == UNITS + 1
             and built["objects_reused"] is False and built["all_inputs_unchanged"] is True,
             "actual original integrated build remains exactly bound")
        bind(self.build_directory / "runtime.hepta", SOURCE)
        bind(self.build_directory / "heptatorch", IMAGE)
        return built

    def restore_800(self, source, bind):
        """Rebuild every old byte; only the explicitly changed bodies come from old800."""
        self.bind_producers(bind)
        need(sha(source) == SOURCE, "complete current integrated HIA source")
        old = bind(self.repository / "tools/current_runtime/source/runtime.hepta", ANCESTOR)
        old_header, old_functions = split_hia(old, 800)
        header, current = split_hia(source, FUNCTIONS)
        common = set(old_functions) & set(current)
        changed = sorted(name for name in common if old_functions[name] != current[name])
        added, removed = sorted(set(current) - set(old_functions)), sorted(set(old_functions) - set(current))
        same = sorted(common - set(changed))
        need(header == old_header and len(same) == 715 and len(changed) == 85
             and len(added) == 1522 and removed == [], "exact entire integrated2322 to original800 delta")
        restored = old_header + b"".join(old_functions[n] if n in changed else current[n] for n in old_functions)
        need(restored == old and sha(restored) == ANCESTOR, "complete original800 source recovered using715 actual bodies")
        roundtrip = header + b"".join(old_functions[n] if n in same else current[n] for n in current)
        need(roundtrip == source, "complete successor source round trip")
        proof = dict(schema="heptatorch.integrated2322.original800-complete-source-inverse.v1",
                     source=identity(source), ancestor=identity(old), whole_inverse_exact=True,
                     complete_successor_roundtrip=True, actual_functions=FUNCTIONS, historical_functions=800,
                     unchanged_functions=same, modified_functions=changed, added_functions=added, removed_functions=removed,
                     unchanged_bodies_from_actual_successor=True,
                     modified_body_bindings={n:dict(original=identity(old_functions[n]), current=identity(current[n])) for n in changed},
                     added_body_bindings={n:identity(current[n]) for n in added},
                     semantic_compatibility_inferred_from_inverse=False, previous_PASS_transferred=False)
        return restored, proof


def module(raw, path, name, extra=None):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    result.__dict__.update(extra or {})
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

"""Actual2699 three-build admission; original800 source proof remains historical."""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHARED = ROOT / "tests/common2699_original_logical_v1/binding.py"
SHARED_SHA = "95f7a544c7611f8a4c815f4e09d631bc8fbd505fc216f331e540e83e5281fb42"
import hashlib
if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA:
    raise ValueError("whole frozen independent2699 build/context support")
spec = importlib.util.spec_from_file_location("signbit97_original_build_support", SHARED)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
need, sha, identity, read, dump, module, span, Inputs = (
    getattr(s, name) for name in ("need", "sha", "identity", "read", "dump", "module", "span", "Inputs"))
SOURCE, IMAGE, image = s.SOURCE, s.IMAGE, s.image
PINS = json.loads(read(HERE / "original-inputs.json"))["files"]
OLD = ROOT / "tests/signbit"
OWN = ("binding.py", "derive.py", "entry.py", "read.py", "retained.py", "protocol.py",
       "run.py", "check.py", "profile_check.py", "custody.py", "custody_check.py", "original-inputs.json", "README.md")


def original(relative):
    raw = read(ROOT / relative)
    pin = PINS[relative]
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
         "every fixed original signbit source byte: " + relative)
    need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == pin["git_blob"],
         "complete immutable original Git object")
    return raw


def source_paths():
    return sorted({*s.source_paths(), *(HERE / name for name in OWN), *(ROOT / name for name in PINS)})


def source_census():
    for relative in PINS:
        original(relative)
    return {str(path): identity(read(path)) for path in source_paths()}


def context_derivation():
    raw = read(SHARED, SHARED_SHA)
    # Keep the entire original class, including every build/input predicate.
    import ast
    cls = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef) and n.name == "Context")
    body = b"".join(raw.splitlines(keepends=True)[cls.lineno - 1:cls.end_lineno])
    need(body.count(b"logical147") == 3, "exact context schema and two diagnostic sites")
    derived = body.replace(b"logical147", b"signbit97")
    need(derived.replace(b"signbit97", b"logical147") == body, "whole original Context inverse")
    return derived, dict(original=identity(body), derived=identity(derived),
        whole_class_inverse=True, only_changed_token="logical147 -> signbit97")


_context_body, CONTEXT_DERIVATION = context_derivation()
_context_module = module(_context_body, HERE / "binding.py", "signbit97_complete_original_context",
    dict(Path=Path, read=read, need=need, json=json, identity=identity,
         SOURCE=SOURCE, IMAGE=IMAGE, image=image))


class Context(_context_module.Context):
    def original800_sha256(self, bind):
        # The actual candidate admission remains2699. This is the separate full
        # historical source body which its entire inverse has already recovered.
        raw = bind(ROOT / "tools/current_runtime/source/runtime.hepta", image.base.ANCESTOR)
        inverse = self.proof["complete_original800_source_inverse"]
        need(inverse["ancestor"] == identity(raw)
             and inverse["source"] == identity(bind(self.outer.parent / "aggregate.hepta", SOURCE))
             and inverse["whole_inverse_exact"] is True and inverse["complete_successor_roundtrip"] is True,
             "historical800 full bytes are explicitly linked to this actual2699 full inverse")
        return sha(raw)


def make_build_config(output, outer, parent, common, donor):
    value = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
        original_repository=str(ROOT), build_directory=str(outer.parent / "native"),
        derivations_directory=str(output / "derivations"),
        build_inputs=dict(schema=image.BUILD_CONFIG_SCHEMA,
            outer_reports={"2699": str(outer), "2678": str(parent), "2671": str(common)},
            donor_parent_source=str(donor)), producers=source_census())
    path = output / "build-inputs.json"
    dump(path, value)
    return path

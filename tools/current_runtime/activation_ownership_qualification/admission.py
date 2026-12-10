#!/usr/bin/env python3
"""Bind actual source, post-build proof and complete observers before any worker."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("combined qualification admission: " + message)


def load(path, name, expected):
    before = path.lstat()
    need(path.is_file() and not path.is_symlink() and before.st_nlink == 1,
         "one complete canonical qualification source")
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete frozen qualification source pin")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def sources():
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "original unoptimized CPython3.12 source and observer admission")
    source_raw = (HERE / "source-contract.json").read_bytes()
    source = json.loads(source_raw)
    need(source["local_inputs"]["admission.py"] == sha(Path(__file__).read_bytes()),
         "this whole qualification callback was fixed before matrix execution")
    p = load(HERE / "project.py", "combined_admitted_complete_project", source["local_inputs"]["project.py"])
    d = load(HERE / "derive_components.py", "combined_admitted_complete_observers",
             source["local_inputs"]["derive_components.py"])
    qualification_raw = p.read(HERE / "qualification-contract.json")
    generated, locked, components = d.generate_all(sha(qualification_raw))
    need(locked["source_contract_sha256"] == sha(source_raw)
         and locked["actual"]["admission_sha256"] == source["local_inputs"]["admission.py"],
         "one complete original cold source and post-build observer binding")
    watched = p.verify_inputs()

    def bind(path, expected=None):
        raw = p.read(path, expected)
        need(path not in watched or watched[path] == raw, "single complete source or proof identity")
        watched[path] = raw
        return raw

    bind(HERE / "qualification-contract.json", sha(qualification_raw))
    for role in locked["negative_fixture"].values():
        bind(Path(role["path"]), role["sha256"])
    for (key, role), (raw, proof) in generated.items():
        need(bind(d.generated_path(key, role, components[key]), proof["derived_sha256"]) == raw,
             "every byte of all nine executed observers is bound before spawning")
    need(all(p.read(path) == raw for path, raw in watched.items()), "all source and proof inputs unchanged")
    return p, locked, watched


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one complete actual repository")
    return sources()[2]


def verify_source(candidate, bind):
    p, locked, watched = sources()
    need(p.sha(candidate) == locked["actual"]["source_sha256"]
         and len(p.bodies(candidate)) == locked["actual"]["functions"],
         "the complete qualified cold source and function census")
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "complete pre-spawn source or proof bytes")
    original, proof = p.verify_source(candidate, bind)
    for path, raw in watched.items():
        need(p.read(path) == bind(path, sha(raw)) == raw, "all prebound complete bytes remain unchanged")
    return original, proof

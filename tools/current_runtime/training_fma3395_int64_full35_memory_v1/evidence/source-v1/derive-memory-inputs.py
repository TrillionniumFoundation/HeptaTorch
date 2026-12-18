#!/usr/bin/env python3
"""Derive bounded retention while preserving every complete input admission."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPOSITORY = ROOT / "repository"
OLD = REPOSITORY / "tools/current_runtime/training_fma3395_int64_full35_v1"
NEW = REPOSITORY / "tools/current_runtime/training_fma3395_int64_full35_memory_v1"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def save(name, raw):
    path = NEW / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError("existing independent source differs: " + name)
    else:
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o644)

def derive(original, rows):
    current = original
    edits = []
    for label, before, after in rows:
        before, after = before.encode(), after.encode()
        if current.count(before) != 1 or after in current:
            raise ValueError("one complete source context: " + label)
        current = current.replace(before, after, 1)
        edits.append(dict(label=label, before=before.decode(), after=after.decode(), count=1))
    inverse = current
    for row in reversed(edits):
        before, after = row["before"].encode(), row["after"].encode()
        if inverse.count(after) != 1:
            raise ValueError("one complete inverse context: " + row["label"])
        inverse = inverse.replace(after, before, 1)
    if inverse != original:
        raise ValueError("complete original file inverse")
    compile(current, "<derived whole source>", "exec", dont_inherit=True, optimize=0)
    return current, dict(basis=pin(original), candidate=pin(current), edits=edits,
                        whole_original_inverse=True, source_checks_removed=False,
                        resource_limits_modified=False)

profile = (OLD / "profile.py").read_bytes()
prepare = (OLD / "prepare_execution.py").read_bytes()
profile_rows = [
    ("actual independent executing file and explicit unchanged physical policy directory",
     "HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]\n",
     "EXECUTION_HERE = Path(__file__).resolve().parent\nROOT = EXECUTION_HERE.parents[2]\nHERE = ROOT / \"tools/current_runtime/training_fma3395_int64_full35_v1\"\n"),
    ("reuse parent immutable bytes only after the original complete-byte equality check",
     "        if self.parent_bind is not None:\n            need(self.parent_bind(path, expected) == raw, \"caller and physical complete input bytes agree\")\n",
     "        if self.parent_bind is not None:\n            parent_raw = self.parent_bind(path, expected)\n            need(parent_raw == raw, \"caller and physical complete input bytes agree\")\n            if type(parent_raw) is bytes:\n                raw = parent_raw\n"),
    ("retain the original immutable snapshot after every original repeated-read predicate passes",
     "        if path in self.values:\n            need(raw == self.values[path] and identity(after) == self.identities[path], \"file changed after first binding\")\n        self.values[path] = raw\n",
     "        if path in self.values:\n            need(raw == self.values[path] and identity(after) == self.identities[path], \"file changed after first binding\")\n            raw = self.values[path]\n        self.values[path] = raw\n"),
]
prepared_profile, profile_proof = derive(profile, profile_rows)
prepare_rows = [
    ("actual executing source and explicit original relative-helper directory",
     "HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]\n",
     "EXECUTION_HERE = Path(__file__).resolve().parent\nROOT = EXECUTION_HERE.parents[2]\nHERE = ROOT / \"tools/current_runtime/training_fma3395_int64_full35_v1\"\n"),
    ("load the whole memory-preserving Inputs successor at its actual physical path",
     "    profile_path = ROOT / \"tools/current_runtime/training_fma3395_int64_full35_v1/profile.py\"\n",
     "    profile_path = ROOT / \"tools/current_runtime/training_fma3395_int64_full35_memory_v1/profile.py\"\n"),
]
prepared_prepare, prepare_proof = derive(prepare, prepare_rows)
save("basis-profile.py", profile)
save("basis-prepare_execution.py", prepare)
save("profile.py", prepared_profile)
save("prepare_execution.py", prepared_prepare)
save("profile-inverse.json", encoded(profile_proof))
save("prepare-inverse.json", encoded(prepare_proof))
save("README.md", ("# Complete input retention successor\n\n"
    "The two previous 206 preparations were killed by the host OOM mechanism. "
    "The original Inputs.recheck keeps its full list of first-read byte objects while "
    "Inputs.bind formerly replaced them with new, equal byte objects. This successor "
    "retains each original immutable snapshot after the same complete file read, "
    "parent equality, before/after physical identity, SHA256, and first-read equality "
    "checks. Nested bindings can share the parent's immutable bytes only after "
    "the original full equality assertion. No cached content substitutes for an actual "
    "read. The original recheck function remains byte-for-byte unchanged.\n\n"
    "Both complete originals and both whole-file inverse ledgers are included. "
    "The original policy, source helpers, cold readers, 206 observers, 2829 validation "
    "members, numerical expectations, Owner predicates, and all resource thresholds "
    "remain required. The executing successor paths are distinct; HERE explicitly "
    "identifies the unchanged original relative inputs. Source validation grants no "
    "native, Torch, original33, F641124/1175, or original35/16365 qualification.\n").encode())
print(json.dumps({"profile": pin(prepared_profile), "prepare": pin(prepared_prepare),
                  "profile_edits": len(profile_rows), "prepare_edits": len(prepare_rows)}, sort_keys=True))

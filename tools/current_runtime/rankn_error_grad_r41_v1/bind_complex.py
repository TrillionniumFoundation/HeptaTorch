#!/usr/bin/env python3
"""Make an inverse-verified product-only binding of the frozen v19 complex qualifier."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import stat
import sys

OLD_QUALIFIER = {"bytes": 48584, "sha256": "6c837cceb4197b86c82bdf8d392dcc439e0846673dc6cdece0d7679430bd7fc3"}
CLIENT_INDEX = {"bytes": 1649, "sha256": "749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
OLD = (
    'PRODUCTS = copy.deepcopy(ORIGINAL_LOST_PRODUCTS)\n'
    'PRODUCTS["image"] = {"bytes": 15028224, "sha256": "6175edbbc16bd9dd038eb7016885ecc0057f894e2bd09616ab198692057f95df"}\n'
    'PRODUCTS["manifest"] = {"bytes": 7992, "sha256": "5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0"}\n'
).encode()

def need(value, message):
    if not value:
        raise RuntimeError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def state(path):
    st = path.lstat()
    need(stat.S_ISREG(st.st_mode) and not path.is_symlink(), "regular direct file")
    return {k: str(getattr(st, k)) for k in FIELDS}

def read(path, expected=None):
    before = state(path)
    raw = path.read_bytes()
    need(state(path) == before, "source changed while read")
    if expected is not None:
        need(pin(raw) == expected, "fixed original source bytes")
    return raw, before

def save(path, raw):
    with path.open("xb") as f:
        f.write(raw)
    need(path.read_bytes() == raw, "written whole bytes readback")

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "native", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("image", "runtime", "manifest"):
        p.add_argument("--expected-" + name + "-sha256", required=True)
    p.add_argument("--generation", required=True)
    a = p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "run -I -S -B without optimization")
    for path in (a.repository, a.native, a.output):
        need(path.is_absolute() and ".." not in path.parts
             and not any(p.is_symlink() for p in (path, *path.parents)), "direct absolute path")
    need(not a.output.exists(), "fresh binding output")
    package = a.repository / "tools/current_runtime/rankn_f64_complex_joint_r41_v1"
    qualifier_path = package / "qualify_complex.py"
    index_path = package / "frontend-after-index.json"
    original, original_state = read(qualifier_path, OLD_QUALIFIER)
    index, index_state = read(index_path, CLIENT_INDEX)
    products, watches = {}, {str(qualifier_path): original_state, str(index_path): index_state}
    for name, file in (("image", "heptatorch"), ("runtime", "runtime.hepta"), ("manifest", "manifest.json")):
        path = a.native / file
        raw, before = read(path)
        products[name] = pin(raw)
        need(products[name]["sha256"] == getattr(a, "expected_" + name + "_sha256"),
             "explicit candidate product " + name)
        watches[str(path)] = before
    raw_build, build_state = read(a.native / "build.json")
    build = json.loads(raw_build)
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False
         and build["functions"] == 3965 and len(build["units"]) == 42
         and len(build["processes"]) == 43
         and build["native_bytes"] == products["image"]["bytes"]
         and build["native_sha256"] == products["image"]["sha256"]
         and build["source_sha256"] == products["runtime"]["sha256"]
         and build["manifest_sha256"] == products["manifest"]["sha256"], "actual fresh cold products")
    watches[str(a.native / "build.json")] = build_state
    new = ("PRODUCTS = " + repr(products) + "\n").encode()
    generation_old = b'"native_recovery_generation": "AI395 recovery-r2"'
    generation_new = ('"native_recovery_generation": ' + repr(a.generation)).encode()
    transformed, changes = original, []
    for old, replacement, reason in (
        (OLD, new, "Only explicitly pinned candidate native products"),
        (b'b["functions"] == 3964', b'b["functions"] == 3965',
         "Exact V25 cold function count: one retained-gradient helper"),
        (b"""b'build["functions"]==3964'""", b"""b'build["functions"]==3965'""",
         "Exact V25 nested cold function count; original numerical population unchanged"),
        (generation_old, generation_new, "Accurate generation metadata")):
        need(transformed.count(old) == 1, "unique literal product binding")
        transformed = transformed.replace(old, replacement)
        changes.append({"old_base64": base64.b64encode(old).decode(),
                        "new_base64": base64.b64encode(replacement).decode(), "reason": reason})
    restored = transformed
    for change in reversed(changes):
        old, new_bytes = base64.b64decode(change["old_base64"]), base64.b64decode(change["new_base64"])
        need(restored.count(new_bytes) == 1, "unique complete inverse")
        restored = restored.replace(new_bytes, old)
    need(restored == original, "complete source bytes inverse")
    compile(transformed, str(a.output / "qualify_complex.py"), "exec")
    a.output.mkdir()
    save(a.output / "qualify_complex.original.py", original)
    save(a.output / "qualify_complex.py", transformed)
    save(a.output / "frontend-after-index.json", index)
    for path, before in watches.items():
        need(state(Path(path)) == before, "candidate binding input changed")
    proof = {
        "schema": "heptatorch.frozen-complex184.product-only-binding.v1",
        "status": "PASS_BINDING_ONLY", "runtime_qualified": False,
        "original": pin(original), "bound": pin(transformed), "products": products,
        "client_index": CLIENT_INDEX, "generation": a.generation,
        "changes": changes, "whole_source_inverse": True,
        "all_observers_references_comparators_and_population_unchanged": True,
        "original_scope": [32, 64, 16, 72], "original_commit": "2ea3bf601860302c715c0cc765430c8aef217bee",
        "input_nine_fields_unchanged": True, "input_physical": watches,
        "full_pytorch_rewrite_complete": False
    }
    save(a.output / "binding.json", (json.dumps(proof, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({"status": proof["status"], "bound": proof["bound"], "products": products}), flush=True)

if __name__ == "__main__":
    main()

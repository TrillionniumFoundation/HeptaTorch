#!/usr/bin/env python3
"""Preserve every938 body except two F32 empty-view lifetime predicates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PREDECESSOR = "57d17f8fdd266ebb7aaf3800a04b1387a9a6433b5d73b9d21dd9f8ff33a6a409"
FUNCTIONS = 938
TARGET = "native_f32_empty_byte_offset_live"
BASE_PATH = RUNTIME / "parameterized_threshold_f32/project.py"
BASE_SHA = "9545130ff11600b32ab0dd3a7fb12d5b559a59ca7f03dbbe38accc8283fe08e5"
REPLACEMENTS = (
    (b"  dead:bool = compare.ne(live,one_d)\n",
     b"  dead:bool = compare.eq(live,zero_d)\n"),
    (b"  bad_reserved:bool = compare.ne(reserved,zero_d)\n",
     b'  retained_flag_limit:u64 = const() {"value":3}\n'
     b"  bad_reserved:bool = compare.gt(reserved,retained_flag_limit)\n"),
)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(condition, message):
    if not condition:
        raise ValueError(message)

def bodies(raw):
    result = {}
    for m in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        end = raw.find(b"\nend\n", m.start())
        name = m[1].decode("ascii")
        need(name not in result and end >= 0, "unique complete HIA definitions required")
        result[name] = raw[m.start():end + 5]
    return result

def base():
    raw = BASE_PATH.read_bytes()
    need(sha(raw) == BASE_SHA and not BASE_PATH.is_symlink(), "exact frozen threshold projector required")
    spec = importlib.util.spec_from_file_location("empty_f32_previous_threshold", BASE_PATH)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(BASE_PATH), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def contract():
    need(not sys.flags.optimize, "source assertions must stay enabled")
    return json.loads((HERE / "source-contract.json").read_bytes())

def verify_inputs(repository):
    need(repository == REPOSITORY, "exact repository source root required")
    c = contract()
    result = dict(base().verify_inputs(REPOSITORY))
    result[BASE_PATH] = BASE_PATH.read_bytes()
    for relative, wanted in c["local_inputs"].items():
        need(Path(relative).name == relative, "single component filename required")
        p = HERE / relative
        need(p.is_file() and not p.is_symlink(), "regular component file required")
        raw = p.read_bytes()
        need(sha(raw) == wanted, "empty-view lifetime input changed: " + relative)
        result[p] = raw
    return result

def apply_extension(predecessor):
    c = contract()
    verify_inputs(REPOSITORY)
    need(sha(predecessor) == PREDECESSOR == c["predecessor_sha256"], "exact frozen938 predecessor required")
    old = bodies(predecessor)
    need(len(old) == FUNCTIONS and TARGET in old, "complete938 inventory required")
    need(sha(old[TARGET]) == c["old_body_sha256"], "original F32 empty predicate changed")
    for name, wanted in c["native_dependencies"].items():
        need(name in old and sha(old[name]) == wanted, "lifetime dependency changed: " + name)
    replacement = old[TARGET]
    for before, after in REPLACEMENTS:
        need(replacement.count(before) == 1, "one exact F32 lifetime replacement required")
        replacement = replacement.replace(before, after, 1)
    kernel = (HERE / "liveness.hepta").read_bytes()
    need(replacement == kernel and sha(kernel) == c["new_body_sha256"], "two-site complete body derivation required")
    need(predecessor.count(old[TARGET]) == 1, "unique whole body source occurrence required")
    candidate = predecessor.replace(old[TARGET], kernel, 1)
    actual = bodies(candidate)
    need(list(actual) == list(old), "function count and definition order must remain exact")
    need([name for name in old if actual[name] != old[name]] == [TARGET], "only the declared F32 function may change")
    inverse = kernel
    for before, after in reversed(REPLACEMENTS):
        need(inverse.count(after) == 1, "one inverse site required")
        inverse = inverse.replace(after, before, 1)
    need(inverse == old[TARGET] and candidate.replace(kernel, inverse, 1) == predecessor,
         "whole body and complete source inverse required")
    need(sha(candidate) == c["source_sha256"], "complete successor digest changed")
    return candidate

def predecessor(parent):
    need(sha(parent) == PARENT, "exact fixed858 source required")
    previous = base().project(parent)
    need(sha(previous) == PREDECESSOR, "exact frozen938 lineage required")
    return previous

def project(parent):
    return apply_extension(predecessor(parent))

def verify(parent, candidate):
    previous = predecessor(parent)
    need(candidate == apply_extension(previous), "complete empty-view lifetime successor differs")
    inherited = base().verify(parent, previous)
    return dict(schema="heptatorch.empty-f32-view-ad-lifetime-source.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", source_sha256=sha(candidate),
        predecessor_sha256=sha(previous), parent_sha256=sha(parent), functions=FUNCTIONS,
        changed_functions=[TARGET], added_functions=[], unchanged_predecessor_functions=937,
        whole_body_inverse_verified=True, whole_source_inverse_verified=True,
        complete_source_inverse_chain_verified=True, predecessor_admission=inherited,
        predicate_changes=2, descriptor_reference_count_minimum=1, retained_flags_maximum=3,
        geometry_handle_storage_version_offset_tag_checks_unchanged=True,
        all_half_and_f64_predicate_bodies_unchanged=True,
        source_contract_sha256=sha((HERE / "source-contract.json").read_bytes()),
        native_execution_performed=False, numerical_qualification_transferred=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    raw = project(parent)
    proof = verify(parent, raw)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_bytes(raw)
    (a.output / "projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(a.output / "aggregate.hepta"), "--name", "native-f32-empty-view-ad-lifetime",
        "--prefix", "emptyf32viewad", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(proof, sort_keys=True))
if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Select an explicit F64 trunc bit profile without changing existing packages."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMBINED2431 = "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d"
PROFILE = "compatible-preserve"
ALIASES = {
    "rankn_f64_unary_value": "f64_trunc_profile_previous_rankn_value",
    "opt_in_round_f64_word": "f64_trunc_profile_previous_legacy_word",
}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete stable source file: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed complete source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return result


def renamed(body, old, new):
    prefix = ("fn " + old + "(").encode()
    replacement = ("fn " + new + "(").encode()
    need(body.count(prefix) == 1 and replacement not in body, "one complete symbol rename")
    return body.replace(prefix, replacement, 1)


def inverse(source, expected_parent_sha256):
    """Prove and return the exact parent, including all non-function bytes."""
    lock = json.loads(read(HERE / "source-lock.json"))
    wrappers = functions(read(HERE / "kernels.hepta", lock["kernels_sha256"]))
    current = functions(source)
    need(set(wrappers) == set(ALIASES), "exact explicit profile function set")
    tail = b"".join(current[alias] for alias in ALIASES.values())
    need(source.endswith(tail), "retained aliases form the exact composition suffix")
    parent = source[:-len(tail)]
    for name, alias in ALIASES.items():
        need(current[name] == wrappers[name], "exact selected profile wrapper: " + name)
        original = renamed(current[alias], alias, name)
        need(sha(original) in lock["accepted_parent_functions"][name], "fixed retained original: " + name)
        need(parent.count(wrappers[name]) == 1, "one complete selected wrapper")
        parent = parent.replace(wrappers[name], original, 1)
    need(sha(parent) == expected_parent_sha256, "complete parent byte inverse")
    return parent


def compose(parent_path, expected_parent_sha256=COMBINED2431, profile=PROFILE):
    need(profile == PROFILE, "explicit supported F64 trunc profile")
    need(isinstance(expected_parent_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256),
         "explicit complete parent SHA-256")
    parent = read(parent_path, expected_parent_sha256)
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    kernels = read(HERE / "kernels.hepta", lock["kernels_sha256"])
    wrappers, before = functions(kernels), functions(parent)
    need(set(wrappers) == set(ALIASES), "only the two explicit scalar wrappers")
    need(not (set(ALIASES.values()) & set(before)), "profile not already composed")
    for name, digest in lock["dependencies"].items():
        need(name in before and sha(before[name]) == digest, "fixed complete dependency: " + name)
    source, added = parent, []
    for name, alias in ALIASES.items():
        need(name in before and sha(before[name]) in lock["accepted_parent_functions"][name],
             "fixed complete inherited scalar body: " + name)
        need(source.count(before[name]) == 1, "one entire original body")
        source = source.replace(before[name], wrappers[name], 1)
        added.append(renamed(before[name], name, alias))
    source += b"".join(added)
    after = functions(source)
    changes = [name for name in before if before[name] != after[name]]
    need(set(changes) == set(ALIASES) and set(after) == set(before) | set(ALIASES.values())
         and len(after) == len(before) + 2, "two replacements and exactly two retained aliases")
    need(inverse(source, expected_parent_sha256) == parent, "complete supplied parent recovered")
    need(read(parent_path) == parent and read(HERE / "source-lock.json") == lock_raw
         and read(HERE / "kernels.hepta") == kernels, "composition inputs unchanged")
    inputs = {}
    for path in (Path(parent_path).resolve(), HERE / "kernels.hepta", HERE / "source-lock.json", Path(__file__).resolve()):
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    report = dict(schema="heptatorch.f64-trunc-profile.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", profile=profile, source_sha256=sha(source),
        source_bytes=len(source), parent_source_sha256=sha(parent), parent_functions=len(before),
        functions=len(after), changed_parent_functions=changes, unchanged_parent_functions=len(before) - 2,
        added_functions=list(ALIASES.values()), complete_parent_inverse=True,
        inherited_dispatch_geometry_allocation_ownership_unchanged=True,
        numerical_change="F64 trunc preserves signaling NaN sign and payload, including the signaling bit",
        reference_environment={"MKL_CBWR": "COMPATIBLE", "ATEN_CPU_CAPABILITY": "avx2"},
        universal_nan_bit_guarantee=False, inputs=inputs, native_executed=False,
        torch_executed=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=COMBINED2431)
    parser.add_argument("--profile", choices=[PROFILE], required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent.resolve(strict=True), args.expected_parent_sha256, args.profile)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()

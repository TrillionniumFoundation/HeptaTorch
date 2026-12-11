"""Whole-file source derivations for the fixed original35 dtype observers.

This module has no candidate image constant. Only the physical-admission binder
may instantiate a production module after the actual 1173 cold pair succeeds.
"""
import hashlib
import json
import re

SOURCE = "00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
PROJECT = "7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
CONTRACT = "abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
OLD_SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
OLD_NATIVE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"
ORIGINALS = {
    "prepare_f64.py": "282d494a09c9d42ad48558f2750169c132f6c4f2bdbfb0950a2dccb1356b898b",
    "patch_f64.py": "aafa6ab0abe210647703018f5fc1609f2c8f6c4f9e2461995cd6f50c55c3c51e",
    "f64_sqrt_successor.py": "b75ba9b30d2615d4d5eb061ae1c1ce36812b8e08da30d8fb697e26404deb3b27",
    "prepare_unique_reference.py": "365afbe3016156771daa23b1e4fd71e650dec0a931fe2fcad34c8941297f14a1",
    "prepare_original35.py": "cd006cc9437d31d8b3cb14a62c3b6e8be7e2072109591d49b1860a13c6ea3cce",
    "patch_original35.py": "a08953fff66f59dff7afc9484c461a5e1815de34bc48f372c7fb483b45237dda",
    "run_original35.py": "3eef53ae631b8397edb293d9ff0fd36e602c88e092ac465bcf5b8eb4889bd470",
    "f64-source-contract.json": "43e57ae97bf810fa21bbdaa3039e5b8d27b464edfc4d27fde2c69c897c490951",
    "f64-overlay-contract.json": "e9abdd047c834760851ad12ad6991f94ab5174cb12d63272b355c8b3cdeb3a9b",
    "original35-source-contract.json": "3257f94077309a1907e47383f61cbca1e28de070643a933ba1a0ca80c72d803c",
}
OLD_OBSERVERS = {
    "tests/current_runtime_f64_fixtures.py": "c0f3118720803c911d69c9ea8a96950fec58df49075408c38634c72663630031",
    "tests/current_runtime_f64_readback.py": "370fdc2ea17824aee7c9d941bccd3ea0b8804142cd20c4c4521258e29b9fab9e",
    "tests/qualify_current_runtime.py": "4e12bef629d83d79ec62129ed337720593037976407264cff33d250422d002df",
}
UNCHANGED = ("f64_sqrt_successor.py", "f64-overlay-contract.json", "run_original35.py")
CONFIG_KEYS = frozenset(("native_sha256", "observer_sha256", "module_name"))
MODULE_PREFIX = "original35_activation1217_common_dtype_bound_"

def need(value, message):
    if not value:
        raise ValueError("original35 activation1173 dtype template: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def digest(value):
    need(type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None,
         "one complete lowercase SHA256")
    return value

def validate_config(config):
    need(type(config) is dict and set(config) == CONFIG_KEYS, "exact binding fields; unknown fields refuse")
    digest(config["native_sha256"])
    pins = config["observer_sha256"]
    need(type(pins) is dict and set(pins) == set(OLD_OBSERVERS), "all three actual observer identities")
    for pin in pins.values():
        digest(pin)
    name = config["module_name"]
    need(type(name) is str and name.startswith(MODULE_PREFIX)
         and re.fullmatch("[a-z][a-z0-9_]*", name) is not None,
         "one independent sibling bound module")
    return config

def validate_originals(originals):
    need(type(originals) is dict and set(originals) == set(ORIGINALS), "all ten complete frozen original inputs")
    for name, expected in ORIGINALS.items():
        need(type(originals[name]) is bytes and sha(originals[name]) == expected,
             "complete frozen original source: " + name)

def edit(raw, before, after, label, rows, count=1):
    before, after = before.encode(), after.encode()
    need(before and raw.count(before) == count, "exact complete source anchor: " + label)
    if before == after:
        return raw
    need(after not in raw, "unambiguous new inverse anchor: " + label)
    result = raw.replace(before, after)
    need(result.count(after) == count, "exact replacement count: " + label)
    rows.append(dict(label=label, before=before.decode(), after=after.decode(), count=count))
    return result

def restore(raw, proof):
    need(type(raw) is bytes and sha(raw) == proof["derived_sha256"], "whole derived file identity")
    value = raw
    for row in reversed(proof["edits"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(value.count(after) == row["count"], "complete inverse anchor")
        value = value.replace(after, before)
    need(sha(value) == proof["original_sha256"], "entire original file recovered")
    return value

def render(originals, config):
    """Pure transformation. Its result alone is not physical candidate admission."""
    validate_originals(originals)
    validate_config(config)
    module = config["module_name"]
    target = "tools/current_runtime/" + module
    result, proofs = {}, {}
    for name in ORIGINALS:
        if name in ("f64-source-contract.json", "original35-source-contract.json"):
            continue
        original = raw = originals[name]
        rows = []
        if name in ("prepare_f64.py", "prepare_original35.py", "prepare_unique_reference.py"):
            raw = edit(raw, 'SOURCE = "' + OLD_SOURCE + '"', 'SOURCE = "' + SOURCE + '"',
                       "actual fixed1173 whole HIA", rows)
            raw = edit(raw, 'IMAGE = "' + OLD_NATIVE + '"',
                       'IMAGE = "' + config["native_sha256"] + '"', "actual admitted two-cold ELF", rows)
            count = raw.count(b"actual1009")
            if count:
                raw = edit(raw, "actual1009", "actual1173", "explicit actual source description", rows, count)
            count = raw.count(b"canonical1009")
            if count:
                raw = edit(raw, "canonical1009", "activation1173", "explicit unchanged image description", rows, count)
        if name == "prepare_f64.py":
            count = raw.count(b"tools/current_runtime/successor_dtype_observers")
            need(count == 3, "all three helper copy/load/config locations")
            raw = edit(raw, "tools/current_runtime/successor_dtype_observers", target,
                       "independent helper namespace", rows, count)
        if name == "patch_f64.py":
            for relative in ("tests/current_runtime_f64_fixtures.py", "tests/current_runtime_f64_readback.py"):
                raw = edit(raw, OLD_OBSERVERS[relative], config["observer_sha256"][relative],
                           "actual complete206 admitted observer: " + relative, rows)
            raw = edit(raw, "complete actual1009 original observer input", "complete actual1173 original observer input",
                       "accurate predecessor identity description", rows)
            raw = edit(raw, "tools/current_runtime/successor_dtype_observers/f64_sqrt_successor.py",
                       target + "/f64_sqrt_successor.py", "new helper explicit import", rows)
        if name == "patch_original35.py":
            raw = edit(raw, 'BASE = "' + OLD_OBSERVERS["tests/qualify_current_runtime.py"] + '"',
                       'BASE = "' + config["observer_sha256"]["tests/qualify_current_runtime.py"] + '"',
                       "actual complete206 admitted coordinator", rows)
        if name.endswith(".py"):
            compile(raw, name, "exec", dont_inherit=True, optimize=0)
        proof = dict(original_sha256=sha(original), derived_sha256=sha(raw),
                     original_bytes=len(original), derived_bytes=len(raw), edits=rows)
        need(restore(raw, proof) == original, "whole original roundtrip: " + name)
        result[name], proofs[name] = raw, proof
    for name in ("f64-source-contract.json", "original35-source-contract.json"):
        original = raw = originals[name]
        old = json.loads(original)
        rows = []
        wanted = dict(old)
        wanted["inputs"] = dict(old["inputs"])
        for child, oldpin in old["inputs"].items():
            need(child in result and oldpin == sha(originals[child]), "complete original contract child")
            newpin = sha(result[child])
            raw = edit(raw, '"' + oldpin + '"', '"' + newpin + '"',
                       "derived complete helper hash: " + child, rows)
            wanted["inputs"][child] = newpin
        need(json.loads(raw) == wanted, "every non-input contract field remains exact")
        proof = dict(original_sha256=sha(original), derived_sha256=sha(raw),
                     original_bytes=len(original), derived_bytes=len(raw), edits=rows)
        need(restore(raw, proof) == original, "whole original contract roundtrip")
        result[name], proofs[name] = raw, proof
    need(set(result) == set(ORIGINALS), "all original helper and contract files preserved")
    for name in UNCHANGED:
        need(result[name] == originals[name], "whole numerical/physical coordinator source unchanged")
    return result, proofs

def verify_render(originals, config, result, proofs):
    expected, expected_proofs = render(originals, config)
    need(type(result) is dict and set(result) == set(expected) and result == expected,
         "only the deterministic whole-file template result is accepted")
    need(proofs == expected_proofs, "every exact ordered source inverse is preserved")
    for name in ORIGINALS:
        need(restore(result[name], proofs[name]) == originals[name], "all ten whole original inverses")
    return dict(original_files=10, whole_file_inverse_files=10,
                unchanged_files=list(UNCHANGED), original87_requests=87,
                mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
                original_groups=35, original_cases=16365, fixed_reference_unique_files=12570,
                original_execution_timeouts_seconds={"f64": 9000, "original35": 45000},
                native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)

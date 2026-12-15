#!/usr/bin/env python3
"""Compose the two fully pinned HIA candidates without rewriting either kernel.

This is a source-only operation. Native execution and independent reference
comparison must be performed against the new source and executable identities.
"""
import argparse
import hashlib
import json
import re
import stat
from pathlib import Path

PINS = {
    "base": (6327497, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6", 2019),
    "autograd": (6387054, "9c6e8f14272484bba69dbb8c4a3b414d387399892e7081b5b165f0bef26bef7d", 2037),
    "transpose": (6350899, "1c397db2248bdaa0ad0520dd4081dae5dd6e687f53581610553e4eac01aaab11", 2026),
}
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}')
SIX = (
    "rankn_transpose_copy_lookup", "rankn_transpose_copy_shape",
    "rankn_transpose_copy_offset", "rankn_transpose_copy_dense",
    "rankn_transpose_copy_emit_response", "rankn_transpose_copy_command",
)
FALLBACK = "rankn_transpose_copy_previous_command"
AUTO_FALLBACK = "typed_autograd217_previous_command"
AUTO_SHARED = frozenset(("command", "private_tensor", "gradient_shape_matches",
    "scalar_previous_dtype_audit", "rankn_descriptor_valid", "u1542_rankn_adview_base_valid"))


def need(ok, label):
    if not ok:
        raise ValueError(label)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def read(path, role):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary complete input: " + role)
    body = path.read_bytes()
    b = path.lstat()
    version = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(version(a) == version(b) and len(body) == a.st_size, "stable input: " + role)
    count, digest, _ = PINS[role]
    need(len(body) == count and identity(body)["sha256"] == digest, "fixed complete input: " + role)
    return body


def functions(raw, count):
    found = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in found}
    need(len(found) == len(bodies) == count, "unique complete function count")
    need(raw == HEADER + b"".join(bodies.values()), "whole program with exact separators")
    return bodies


def rename(raw, old, new):
    start = ("fn " + old + "(").encode()
    need(raw.startswith(start) and raw.count(start) == 1, "unique function header")
    return ("fn " + new + "(").encode() + raw[len(start):]


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for role in PINS:
        parser.add_argument("--" + role, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    original = {role: read(getattr(args, role), role) for role in PINS}
    maps = {role: functions(body, PINS[role][2]) for role, body in original.items()}
    base, auto, trans = (maps[k] for k in ("base", "autograd", "transpose"))
    need(set(auto) >= set(base) and len(set(auto) - set(base)) == 18, "complete autograd parent extension")
    need({k for k in base if base[k] != auto[k]} == AUTO_SHARED, "exact six autograd parent changes")
    need(set(trans) - set(base) == set(SIX) | {FALLBACK}, "exact transpose additions")
    need(set(base) - set(trans) == set(), "complete transpose parent")
    need(all(trans[k] == base[k] for k in base if k != "command"), "all 2018 transpose parent bodies")
    need(rename(trans[FALLBACK], FALLBACK, "command") == base["command"], "original transpose dispatch inverse")
    need(rename(auto[AUTO_FALLBACK], AUTO_FALLBACK, "command") == base["command"], "original autograd dispatch inverse")
    need(not ((set(SIX) | {FALLBACK}) & set(auto)), "disjoint extension symbols")
    need(b'"function":"command"' not in auto["command"], "no self-recursive alias")

    combined = dict(auto)
    combined["command"] = trans["command"]
    for name in SIX:
        combined[name] = trans[name]
    combined[FALLBACK] = rename(auto["command"], "command", FALLBACK)
    body = HEADER + b"".join(combined.values())
    checked = functions(body, 2044)
    externals = {"cg_putw", "rng_next", "rng_next64", "rng_restore", "rng_seed",
                 "rng_unit32", "rng_unit64", "round_f16", "round_bf16"}
    parent_dependencies = {match[1].decode() for raw in base.values() for match in CALL.finditer(raw)}
    need(parent_dependencies - set(base) == externals, "exact original fixed rng03 external interface")
    dependencies = {match[1].decode() for raw in checked.values() for match in CALL.finditer(raw)}
    need(dependencies - set(checked) == externals, "same nine original rng03 external bindings")
    need(all(checked[k] == auto[k] for k in auto if k != "command"), "all 2036 non-dispatch autograd bodies preserved")
    need(all(checked[k] == trans[k] for k in SIX), "all six transpose kernels preserved")

    recovered_auto = HEADER + b"".join(
        rename(checked[FALLBACK], FALLBACK, "command") if k == "command" else checked[k]
        for k in auto)
    need(recovered_auto == original["autograd"], "complete 2037 inverse")
    recovered_trans = HEADER + b"".join(
        rename(checked[AUTO_FALLBACK], AUTO_FALLBACK, FALLBACK) if k == FALLBACK
        else base[k] if k in AUTO_SHARED and k != "command"
        else checked[k] for k in trans)
    need(recovered_trans == original["transpose"], "complete 2026 inverse")

    report = {
        "schema": "heptatorch.combined-transpose-autograd2044.source.v1",
        "status": "PASS_COMPLETE_SOURCE_COMPOSITION_ONLY",
        "inputs": {k: identity(v) for k, v in original.items()}, "candidate": identity(body),
        "functions": 2044, "unchanged_autograd_non_dispatch_functions": 2036,
        "unchanged_transpose_kernels": list(SIX), "complete_autograd_inverse": True,
        "complete_transpose_inverse": True,
        "dispatcher_order": ["wire168", "wire217", "complete2019_dispatcher"],
        "shared_autograd_changes": sorted(AUTO_SHARED - {"command"}),
        "all_direct_HIA_calls_resolved": True, "unchanged_external_bindings": sorted(externals),
        "compiler_executed": False,
        "native_executed": False, "Torch_executed": False,
        "parent_acceptance_transferred": False, "full_contract_increment": 0,
    }
    inverse = {
        "schema": "heptatorch.combined-transpose-autograd2044.inverse.v1",
        "complete_autograd_command_before": auto["command"].decode(),
        "complete_dispatch_after": checked["command"].decode(),
        "complete_dispatch_alias": checked[FALLBACK].decode(),
        "complete_original2019_dispatch": base["command"].decode(),
        "complete_added_six": {k: checked[k].decode() for k in SIX},
        "shared_autograd_before_after": {k: {"before": base[k].decode(), "after": checked[k].decode()}
            for k in sorted(AUTO_SHARED - {"command"})},
        "inputs": report["inputs"], "candidate": report["candidate"],
    }
    args.output.mkdir(parents=True, exist_ok=False)
    for name, data in (("aggregate.hepta", body), ("source-admission.json", encode(report)),
                       ("whole-inverse.json", encode(inverse))):
        path = args.output / name
        with path.open("xb") as stream:
            stream.write(data)
        need(path.read_bytes() == data, "whole output readback")
    need({k: read(getattr(args, k), k) for k in PINS} == original, "all source inputs unchanged")
    print(encode(report).decode(), end="")


if __name__ == "__main__":
    main()

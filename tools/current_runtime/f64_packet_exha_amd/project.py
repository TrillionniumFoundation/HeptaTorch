#!/usr/bin/env python3
"""Compose the measured EXHA sqrt profile into the original F64 packet program."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL_SOURCE = "44a6ff00413829d3cf8f7fbd91fb96a6baf090c3c754882d4361f49ed85a2e56"
ORIGINAL_PROFILE = "8865de92df8a2e6f55ef1b3d7a28d56e05dd228b21a1c53b3f485151f4027dd3"
ORIGINAL_OBSERVER = "bb639f7ef669d34787986ed62e870cc61071adcba1ae4e44e325673e2f75bb03"
EXHA_CONTRACT = "a62949d84eca866e6b82e54d9dedbd249ac0a5e6e952aa1fa59d4daab901e1fc"
OLD_CALL = b'  v411:u64 = call(v397) {"function":"sqrt64"}\n'
NEW_CALL = b'  v411:u64 = call(v397) {"function":"exha_amd_f64_sqrt_word"}\n'
ORIGINAL = "tools/dtype-f64/f64.hepta"
PROFILE = "tools/dtype-f64/profile.json"
EXHA = "tools/current_runtime/f64_sqrt_exha_amd/"
FALLBACK = "tools/current_runtime/f64_sqrt/sqrt_word.hepta"
OBSERVER = "tests/f64_oracle.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("F64 packet EXHA admission: " + message)


def read(relative, digest):
    path = PurePosixPath(relative)
    need(not path.is_absolute() and str(path) == relative and path.parts
         and not {".", ".."}.intersection(path.parts), "canonical relative input path")
    current = ROOT
    need(ROOT.is_absolute() and ROOT.is_dir() and ROOT.resolve() == ROOT,
         "physical repository root")
    for part in path.parts:
        current /= part
        need(not current.is_symlink(), "symlink input refused: " + relative)
    need(current.is_file(), "regular input required: " + relative)
    raw = current.read_bytes()
    need(sha(raw) == digest, "complete input changed: " + relative)
    return raw


def functions(raw):
    matches = list(re.finditer(rb"^fn (\w+)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    need(result and len(matches) == len(result), "unique complete HIA bodies")
    return result


def construct(locked, canonical):
    need(__debug__, "assertions enabled")
    need(locked["schema"] == "heptatorch.f64-packet-exha-source-contract.v1",
         "explicit standalone profile contract")
    raws = {path: read(path, digest) for path, digest in locked["inputs"].items()}
    need(sha(raws[ORIGINAL]) == ORIGINAL_SOURCE
         and sha(raws[PROFILE]) == ORIGINAL_PROFILE
         and sha(raws[OBSERVER]) == ORIGINAL_OBSERVER
         and sha(raws[EXHA + "source-contract.json"]) == EXHA_CONTRACT,
         "original packet and measured Tensor profile identities")
    old = raws[ORIGINAL]
    original_profile = json.loads(raws[PROFILE])
    before = functions(old)
    need(len(before) == original_profile["functions"] == 14
         and {name: sha(body) for name, body in before.items()}
             == original_profile["function_body_sha256"], "all fourteen original packet functions")
    need(sha(canonical) == original_profile["canonical_source_sha256"],
         "original canonical arithmetic donor")
    canonical_functions = functions(canonical)
    for name, digest in original_profile["reused_canonical_functions"].items():
        need(before[name] == canonical_functions[name] and sha(before[name]) == digest,
             "unchanged reused canonical body: " + name)

    exha = json.loads(raws[EXHA + "source-contract.json"])
    need(set(exha["native_dependencies"]) == {"add64", "sub64", "mul64", "widen32"},
         "complete soft arithmetic dependency set")
    for name, digest in exha["native_dependencies"].items():
        need(sha(before[name]) == digest, "exact numerical dependency: " + name)
    need(exha["profile"] == locked["profile"], "same explicit measured CPU/MKL profile")
    primitive = raws[EXHA + "rsqrt-seeds.bin"]
    need(sha(primitive) == exha["primitive_sha256"] and len(primitive) == 32768,
         "complete primitive seed capture")
    generator_path = ROOT / (EXHA + "generate_table.py")
    spec = importlib.util.spec_from_file_location("packet_exha_pinned_table_generator", generator_path)
    generator = importlib.util.module_from_spec(spec)
    exec(compile(raws[EXHA + "generate_table.py"], str(generator_path), "exec",
                 dont_inherit=True, optimize=0), generator.__dict__)
    need(generator.table_source(primitive) == raws[EXHA + "seed_table.hepta"],
         "complete primitive-to-HIA table inverse")
    profile_parts = []
    for name, digest in sorted(exha["kernel_files"].items()):
        raw = raws[EXHA + name]
        need(sha(raw) == digest, "unchanged complete EXHA kernel: " + name)
        profile_parts.append(raw)
    profile_source = b"".join(profile_parts)
    profile_functions = functions(profile_source)
    need(sorted(profile_functions) == sorted(exha["new_profile_functions"])
         and len(profile_functions) == 31, "complete thirty-one function EXHA profile")
    fallback = raws[FALLBACK]
    need(set(functions(fallback)) == {"native_f64_sqrt_word"},
         "unchanged special-value and exact-RNE fallback")
    suffix = fallback + profile_source
    added = functions(suffix)
    need(not (before.keys() & added.keys()) and len(added) == 32,
         "all new names are disjoint from the original packet")
    need(before["entry"].count(OLD_CALL) == old.count(OLD_CALL) == 1
         and NEW_CALL not in old, "one exact existing mode-four call")
    candidate = old.replace(OLD_CALL, NEW_CALL, 1) + suffix
    after = functions(candidate)
    need(len(after) == 46 and after.keys() == before.keys() | added.keys(),
         "complete forty-six function program")
    need({name for name in before if before[name] != after[name]} == {"entry"},
         "all thirteen original arithmetic/support functions remain byte identical")
    need(after["entry"].replace(NEW_CALL, OLD_CALL, 1) == before["entry"],
         "entire packet admission/dispatch entry inverse")
    need(candidate[:-len(suffix)].replace(NEW_CALL, OLD_CALL, 1) == old,
         "whole-file source inverse")
    need(all(after[name] == body for name, body in added.items()),
         "every appended donor body remains byte identical")
    callees = {name.decode("ascii") for name in re.findall(
        rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', candidate)}
    need(callees <= set(after), "all numerical calls resolve inside the pure HIA program")
    need(candidate.count(b"hia-asm.v1") == 1, "one physical complete program header")
    proof = dict(
        schema="heptatorch.f64-packet-exha-source-proof.v1",
        status="PASS_SOURCE_ONLY",
        original_source_sha256=sha(old), source_sha256=sha(candidate),
        functions=46, original_functions=14, unchanged_original_functions=13,
        changed_original_functions=["entry"], changed_original_call_sites=1,
        original_sqrt64_retained_byte_identically=True,
        appended_functions=sorted(added),
        appended_function_sha256={name: sha(body) for name, body in added.items()},
        whole_source_inverse_verified=True, packet_entry_inverse_verified=True,
        all_added_donor_bodies_byte_identical=True, all_calls_resolve_in_program=True,
        primitive_sha256=sha(primitive), all_primitive_table_bytes_verified=True,
        original_observer_sha256=ORIGINAL_OBSERVER, original_observer_modified=False,
        original_failed_reports_modified=False,
        profile=locked["profile"], native_execution_performed=False,
        Torch_executed=False, canonical_credit=False, full_pytorch_rewrite_complete=False)
    return candidate, proof


def project(canonical_source):
    path = HERE / "source-contract.json"
    need(path.is_file() and not path.is_symlink(), "regular local contract")
    locked = json.loads(path.read_bytes())
    need(canonical_source.is_absolute() and canonical_source.resolve() == canonical_source
         and canonical_source.is_file() and not canonical_source.is_symlink(),
         "physical historical canonical source")
    canonical = canonical_source.read_bytes()
    candidate, proof = construct(locked, canonical)
    need(sha(candidate) == locked["candidate_sha256"], "fixed complete projected source identity")
    return candidate, proof


def verify(candidate, canonical_source):
    expected, proof = project(canonical_source)
    need(candidate == expected, "complete candidate differs from the admitted profile")
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--historical-canonical", type=Path, required=True)
    args = parser.parse_args()
    candidate, proof = project(args.historical_canonical)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "program.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    print(json.dumps(proof, sort_keys=True))


if __name__ == "__main__":
    main()

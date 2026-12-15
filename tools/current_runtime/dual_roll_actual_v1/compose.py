#!/usr/bin/env python3
"""Compose both published layout corrections with the complete dual AD runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PINS = {
    "parent": "4594dce401a1428bed33ec6796b7ecf5b2df062a1cc15f8ee68dda60db4eccac",
    "dual": "96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9",
    "common": "ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae",
    "roll": "fabb8559638c029fa98da9aad02eeade9d8912722d01eb4f8ab3dd1b3067b516",
}
CORRECTED_REPEAT = "34ed706154b41332920a7aab3954879df23f3e0730ef444e2b3c63ae04d9e08e"
CORRECTED_ROLL = "09479e950ff60cebad1c67f2ce99a56de758aa33877f110bf7ba2e2d8fa196a6"
MODULES = {
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "dual_roll_v1/compose.py": "a99555b8c0ef54996c4adc10d39c763bf9e44b7a688fc76d5971ec5e5453d1ca",
    "layout_actual_corrections_v1/compose.py": "a454a138bfeb954d9261569c7ebc1b8c1a6b8738503bd32d8f7c04548b06da43",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "rankn_roll_actual_v1/author.py": "f54aae82fdb3c75af1e970124a678172caa738098be30ed5edf53fb8eb368875",
    "typed_backward_ieee_v1/compose.py": "acbd8734dd94f24806721513ea13dcca28860f46bf895f59d46e6326d909f1e2",
}
FALLBACK = "rankn_roll_actual228_previous_command"
FUNCTIONS = 2182
PREFIX = "hiadualactual228"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link complete input: " + str(path))
    raw = path.read_bytes()
    state = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(state(before) == state(path.lstat()) and len(raw) == before.st_size,
         "input changed during complete read: " + str(path))
    need(expected is None or sha(raw) == expected, "whole pinned input: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent, dual, common, roll):
    paths = {name: Path(path).resolve(strict=True)
             for name, path in (("parent", parent), ("dual", dual), ("common", common), ("roll", roll))}
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        fact = identity(raw)
        need(str(path) not in inputs or inputs[str(path)] == fact, "consistent source identity")
        inputs[str(path)] = fact
        return raw

    def inherited_inputs(proof, field="inputs"):
        for path, fact in proof[field].items():
            raw = capture(path, fact["sha256"])
            need(identity(raw) == {key: fact[key] for key in ("bytes", "sha256")},
                 "complete inherited input bytes: " + path)

    raw = {name: capture(path, PINS[name]) for name, path in paths.items()}
    for name, pin in MODULES.items():
        capture(CURRENT / name, pin)
    base = load(CURRENT / "dual_autograd_v1/compose.py", "dual_actual_complete_source_primitives")
    predecessor = load(CURRENT / "dual_roll_v1/compose.py", "dual_actual_original_composition")
    original, parent_proof = predecessor.compose(paths["dual"], paths["common"], paths["roll"])
    need(original == raw["parent"], "reconstruct the complete frozen2174 from all three exact parents")
    inherited_inputs(parent_proof)

    repeat = load(CURRENT / "layout_actual_corrections_v1/compose.py", "dual_actual_published_repeat")
    guarded, repeat_proof = repeat.compose(paths["parent"])
    need(sha(guarded) == CORRECTED_REPEAT and repeat_proof["complete_parent_inverse"]
         and repeat_proof["changed_parent_functions"] == ["rankn_repeat226_shape"],
         "exact published repeat-only2174 correction")
    inherited_inputs(repeat_proof, "input_files")

    roll_module = load(CURRENT / "rankn_roll_actual_v1/compose.py", "dual_actual_published_roll")
    corrected_donor, roll_proof = roll_module.compose(paths["roll"])
    need(sha(corrected_donor) == CORRECTED_ROLL and roll_proof["complete_parent_inverse"]
         and roll_proof["complete_common2102_inverse"], "complete published2130 roll donor")
    inherited_inputs(roll_proof)

    old, guarded_functions, donor, common_functions = (
        base.functions(raw["parent"]), base.functions(guarded),
        base.functions(corrected_donor), base.functions(raw["common"]))
    added_names = roll_proof["added_functions"]
    need(len(old) == len(guarded_functions) == 2174 and len(donor) == 2130
         and len(common_functions) == 2102 and len(added_names) == 8
         and added_names[0] == FALLBACK and not set(added_names) & set(old),
         "complete known inputs and eight disjoint correction additions")
    author = load(CURRENT / "rankn_roll_actual_v1/author.py", "dual_actual_explicit_roll_author")
    derived, router_text = author.generated(guarded_functions)
    need(list(derived) == added_names[1:] and len(derived) == 7,
         "same seven complete published native correction bodies")
    router = capture(CURRENT / "rankn_roll_actual_v1/command.hepta")
    need(router == router_text.encode() == donor["command"],
         "byte-identical published correcting dispatcher")
    for name, text in derived.items():
        need(capture(CURRENT / "rankn_roll_actual_v1" / (name + ".hepta")) == text.encode() == donor[name],
             "byte-identical authored correction function: " + name)

    previous = base.rename(guarded_functions["command"], "command", FALLBACK)
    need(base.rename(previous, FALLBACK, "command") == guarded_functions["command"],
         "whole dual dispatcher preserved as declaration-only alias")
    suffix = previous + b"".join(donor[name] for name in added_names[1:])
    source = base.once(guarded, guarded_functions["command"], router) + suffix
    current = base.functions(source)
    need(len(current) == FUNCTIONS and list(current) == list(old) + added_names,
         "entire2182 population and exact original declaration order")
    need({name for name in old if current[name] != old[name]}
         == {"command", "rankn_repeat226_shape"},
         "only dispatcher and published repeat helper changed")
    need(all(current[name] == donor[name] for name in added_names[1:]),
         "all published roll correction bodies retained")
    repeat_inverse = base.once(source[:-len(suffix)], router, old["command"])
    need(repeat_inverse == guarded, "complete repeat-corrected2174 inverse")
    parent_inverse = base.once(repeat_inverse, guarded_functions["rankn_repeat226_shape"],
                               old["rankn_repeat226_shape"])
    need(parent_inverse == raw["parent"], "complete original2174 inverse")

    # Recover the complete original corrected-roll donor in its own order.
    # Only the explicitly inherited dual shared policies, old dispatcher
    # alias and independent repeat fix differ from that standalone donor.
    donor_differences = {name for name in donor if current[name] != donor[name]}
    expected_differences = ((base.DONOR_CHANGES - {"command"})
                            | {"rankn_roll228_previous_command", "rankn_repeat226_shape"})
    need(donor_differences == expected_differences, "exact shared-policy differences from corrected2130")
    donor_inverse = HEADER + b"".join(
        donor[name] if name in expected_differences else current[name] for name in donor)
    need(donor_inverse == corrected_donor, "whole corrected2130 donor inverse")
    need(base.external(current) == base.external(old), "no additional external runtime dependency")
    need(not any(name.startswith("ua_") for name in current),
         "dual engine retains its existing no-selector implementation")

    checker = load(CURRENT / "typed_backward_ieee_v1/compose.py", "dual_actual_complete_ssa")
    for name, body in current.items():
        checker.check_ssa(name, body)
        need(len(base.abi(body)["parameters"]) <= 16, "native callable ABI bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
    call_audit = roll_module.audit(current, roll_module.functions(rng))
    capture(Path(__file__))
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete composition inputs unchanged")

    proof = dict(
        schema="heptatorch.dual-roll-actual.source.v1",
        status="PASS_COMPLETE_DUAL_AND_CORRECTED_LAYOUT_SOURCE_INVERSES",
        functions=FUNCTIONS, parent_functions=2174, source=identity(source),
        source_sha256=sha(source), source_bytes=len(source),
        prefix=PREFIX, arguments={name: str(path) for name, path in paths.items()},
        parent=identity(raw["parent"]), repeat_corrected_parent=identity(guarded),
        corrected_roll_donor=identity(corrected_donor),
        parent_unchanged_functions=2172,
        changed_parent_functions=["command", "rankn_repeat226_shape"],
        added_functions=added_names,
        complete_parent_inverse=True, complete_repeat_corrected_parent_inverse=True,
        complete_corrected_roll_donor_inverse=True,
        complete_predecessor_reconstruction=True,
        preserved_dual_AD_and_shared_policies=True, family_selector_added=False,
        published_repeat_helper_byte_identical=True,
        published_roll_correction_bodies_byte_identical=True,
        original_roll_numerical_bodies_unchanged=True,
        donor_inverse_restored_functions=sorted(expected_differences),
        all_candidate_ssa_and_branch_arities_checked=len(current),
        complete_call_audit=call_audit, new_external_dependencies=[],
        predecessor_source_admission=parent_proof,
        repeat_source_admission=repeat_proof, roll_source_admission=roll_proof,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        historical_runtime_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return source, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "dual", "common", "roll", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions must be enabled")
    source, proof = compose(args.parent, args.dual, args.common, args.roll)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete written HIA source readback")
    print(json.dumps({key: proof[key] for key in
                     ("status", "functions", "source", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()

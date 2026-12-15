#!/usr/bin/env python3
"""Join the complete frozen2154 dual-AD parent and2122 roll donor over their exact2102 ancestry."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON_SHA = "ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae"
PARENT_SHA = "96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9"
DONOR_SHA = "fabb8559638c029fa98da9aad02eeade9d8912722d01eb4f8ab3dd1b3067b516"
FOUNDATION = ROOT / "tools/current_runtime/dual_autograd_v1/compose.py"
FOUNDATION_SHA = "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3"
DONOR_COMPOSER_SHA = "667df778c0561275ab28eb79cabb66dbe6f6431c714b5dfffa97105a033f558c"
SSA_SHA = "acbd8734dd94f24806721513ea13dcca28860f46bf895f59d46e6326d909f1e2"
FALLBACK = "rankn_roll228_previous_command"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent, common, donor):
    need(sha(FOUNDATION.read_bytes()) == FOUNDATION_SHA, "whole fixed source/ABI primitives")
    base = load(FOUNDATION, "dual_roll_complete_source_primitives")
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = base.read(path, expected)
        inputs[str(path)] = identity(raw)
        return raw
    parent, common, donor = [Path(path).resolve(strict=True) for path in (parent, common, donor)]
    raw_parent, raw_common, raw_donor = [capture(path, pin) for path, pin in
        ((parent, PARENT_SHA), (common, COMMON_SHA), (donor, DONOR_SHA))]
    capture(FOUNDATION, FOUNDATION_SHA)
    donor_path = ROOT / "tools/current_runtime/rankn_roll_v1/compose.py"
    capture(donor_path, DONOR_COMPOSER_SHA)
    original_roll = load(donor_path, "dual_roll_complete_frozen_donor_composer")
    reconstructed_donor, donor_proof = original_roll.compose(common)
    need(reconstructed_donor == raw_donor and donor_proof["complete_parent_inverse"] is True,
         "whole frozen donor is reproduced from its original common2102 source")
    for path, fact in donor_proof["inputs"].items():
        need(identity(capture(path, fact["sha256"])) == fact, "all original donor source inputs")
    p, c, d = [base.functions(raw) for raw in (raw_parent, raw_common, raw_donor)]
    need((len(p), len(c), len(d)) == (2154, 2102, 2122), "all three complete frozen input populations")
    need(list(p)[:len(c)] == list(d)[:len(c)] == list(c), "identical entire ordered common ancestry")
    parent_added, donor_added = set(p) - set(c), set(d) - set(c)
    need(len(parent_added) == 52 and len(donor_added) == 20 and not parent_added & donor_added,
         "complete disjoint AD and roll authored additions")
    parent_changes = {name for name in c if p[name] != c[name]}
    donor_changes = {name for name in c if d[name] != c[name]}
    need(parent_changes == base.DONOR_CHANGES and donor_changes == {"command"},
         "exact preserved dual-AD shared policies and sole roll dispatcher replacement")
    need(donor_added == set(donor_proof["added_functions"]) and FALLBACK in donor_added,
         "every original roll helper and its sole inherited dispatcher alias")
    need(base.rename(d[FALLBACK], FALLBACK, "command") == c["command"],
         "original donor fallback is exactly the common dispatcher")
    need(not any("roll228" in name for name in p) and base.external(p) == base.external(c) == base.external(d),
         "fresh roll namespace and unchanged complete external dependencies")
    for name in c:
        need(base.abi(p[name]) == base.abi(c[name]) == base.abi(d[name]), "all common ABIs unchanged: " + name)
    parent_prefix = base.HEADER + b"".join(p[name] for name in c)
    donor_prefix = base.HEADER + b"".join(d[name] for name in c)
    need(raw_parent.startswith(parent_prefix) and raw_donor.startswith(donor_prefix),
         "entire common-prefix and append-region normal forms")
    parent_tail, donor_tail = raw_parent[len(parent_prefix):], raw_donor[len(donor_prefix):]
    need(set(base.functions(parent_tail)) == parent_added and set(base.functions(donor_tail)) == donor_added,
         "all parent and donor append bytes accounted for")
    parent_common_inverse = parent_prefix
    for name in sorted(parent_changes):
        parent_common_inverse = base.once(parent_common_inverse, p[name], c[name])
    donor_common_inverse = base.once(donor_prefix, d["command"], c["command"])
    need(parent_common_inverse == donor_common_inverse == raw_common,
         "independent whole2102 source inverses from both input branches")

    inherited = base.rename(p["command"], "command", FALLBACK)
    need(base.rename(inherited, FALLBACK, "command") == p["command"], "entire2154 dispatcher retained as one alias")
    imported_tail = base.once(donor_tail, d[FALLBACK], inherited)
    candidate_prefix = base.once(raw_parent, p["command"], d["command"])
    source = candidate_prefix + imported_tail
    after = base.functions(source)
    need(set(after) == set(p) | donor_added and len(after) == len(p) + len(donor_added),
         "complete union without dropping any source function")
    need({name for name in p if after[name] != p[name]} == {"command"},
         "every other2154 parent body remains byte-identical")
    need(all(after[name] == d[name] for name in donor_added - {FALLBACK})
         and after["command"] == d["command"] and after[FALLBACK] == inherited,
         "all nineteen numerical roll kernels and the complete donor router retained")
    parent_inverse = base.once(source[:-len(imported_tail)], d["command"], p["command"])
    candidate_common = base.HEADER + b"".join(after[name] for name in c)
    need(source == candidate_common + parent_tail + imported_tail, "entire combined source normal form")
    donor_inverse = candidate_common + imported_tail
    for name in sorted(parent_changes - {"command"}):
        donor_inverse = base.once(donor_inverse, p[name], d[name])
    donor_inverse = base.once(donor_inverse, inherited, d[FALLBACK])
    need(parent_inverse == raw_parent and donor_inverse == raw_donor,
         "whole2154 parent and2122 donor byte inverses")
    need(base.external(after) == base.external(c), "no new external dependency")
    checker_path = ROOT / "tools/current_runtime/typed_backward_ieee_v1/compose.py"
    capture(checker_path, SSA_SHA)
    checker = load(checker_path, "dual_roll_complete_SSA_and_branch_checker")
    for name, body in after.items():
        checker.check_ssa(name, body)
        need(len(base.abi(body)["parameters"]) <= 16, "unchanged function argument bound")
    dependencies = {}
    for name in sorted(donor_added - {FALLBACK}):
        for called in base.direct(d[name]):
            need(called in after and base.abi(after[called]) == base.abi(d[called]),
                 "entire donor caller/callee ABI: " + name + "/" + called)
            if called in p:
                dependencies[called] = dict(abi=base.abi(after[called]), donor=identity(d[called]),
                    parent=identity(p[called]), current=identity(after[called]),
                    exact_parent_body_preserved=after[called] == p[called],
                    donor_body_equal=after[called] == d[called])
    need(all(fact["exact_parent_body_preserved"] for fact in dependencies.values()),
         "all shared roll dependencies retain the entire dual-AD parent bodies")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(base.read(path, fact["sha256"])) == fact, "complete source inputs unchanged")
    report = dict(schema="heptatorch.dual-roll.source.v1",
        status="PASS_COMPLETE_2154_PARENT_2122_DONOR_AND_2102_ANCESTRY_INVERSES",
        functions=len(after), source=identity(source), source_sha256=sha(source),
        parent=identity(raw_parent), parent_functions=2154, donor=identity(raw_donor), donor_functions=2122,
        common=identity(raw_common), common_functions=2102,
        complete_parent_inverse=True, complete_donor_inverse=True,
        complete_common_inverse_from_parent=True, complete_common_inverse_from_donor=True,
        parent_inverse=identity(parent_inverse), donor_inverse=identity(donor_inverse),
        parent_unchanged_functions=2153, parent_changed_functions=["command"],
        exact_parent_AD_and_shared_bodies_retained=True, donor_added_functions=sorted(donor_added),
        unchanged_donor_numerical_functions=sorted(donor_added - {FALLBACK}),
        entire_donor_dispatcher_retained=True, entire_parent_dispatcher_retained_by_alias=True,
        inherited_dispatcher_alias=dict(name=FALLBACK, parent_body=identity(p["command"]),
            original_donor_alias=identity(d[FALLBACK]), current=identity(inherited), declaration_rename_only=True),
        all_common_ABIs_preserved=True, all_candidate_SSA_and_branch_arities_checked=len(after),
        shared_roll_dependencies=dependencies, new_external_dependencies=[],
        original_roll_source_admission=donor_proof, inputs=inputs, source_only=True,
        native_executed=False, donor_native_qualification_transferred=False,
        parent_native_qualification_transferred=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "common", "donor", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.common, args.donor)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need((args.output / "aggregate.hepta").read_bytes() == source, "complete source written and read back")
    print(json.dumps({k: report[k] for k in ("status", "functions", "source_sha256",
         "complete_parent_inverse", "complete_donor_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()

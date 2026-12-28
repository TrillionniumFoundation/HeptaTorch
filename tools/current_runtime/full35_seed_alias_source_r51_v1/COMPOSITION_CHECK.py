#!/usr/bin/env python3
"""Execute the actual old/new initializer blocks and verify controller lineage."""
import argparse
import hashlib
import itertools
import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).absolute().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    spec = json.loads((HERE / "PATCH_SPEC.json").read_bytes())
    rows = {row["name"]: row for row in spec["functions"]}
    row = rows["normalization_cast_backward_r46_v1"]
    old, new = row["whole_before"], row["whole_after"]
    assert pin(old.encode()) == row["before"] and pin(new.encode()) == row["after"]
    vm = types.ModuleType("_full35_initializer_vm")
    exec(compile((HERE / "FROZEN_VM.py").read_bytes(), str(HERE / "FROZEN_VM.py"), "exec"), vm.__dict__)

    def execute(body, state, updated):
        kind, original_seed, seed_public = state
        memory = {10040: kind, 20216: 123, 20200: seed_public}

        def external(name, values):
            if name == "dptr":
                assert values[0] == "s" and values[1] in (11, 13)
                return {11: 10000, 13: 20000}[values[1]]
            assert name == "getw" and values[0] == "s" and values[1] in memory
            return memory[values[1]]

        machine = vm.VM(body, external)
        machine.entry = "g19"
        values = ["s", 11, 1, 15, 12] + ([original_seed] if updated else [])
        return machine.run(values, {"loop"})

    witnesses = []
    for state in itertools.product((0, 44, 64162), (0, 13), (0, 1, 2)):
        before, after = execute(old, state, False), execute(new, state, True)
        assert before["reached"] == after["reached"] == "loop"
        assert after["arguments"][:-1] == before["arguments"]
        assert before["arguments"][6] == (1 if state[0] == 0 else 0)
        expected_identity = 123 if state[1] != 0 and state[2] != 0 else 0
        assert after["arguments"][-1] == expected_identity
        witnesses.append(dict(state=list(state), preserved_loop_arguments=before["arguments"], seed_storage_identity=expected_identity))
    mutations = []
    for name, find, replacement, state in (
        ("lost-layout-with-explicit-seed",
         "seed_storage_lookup(v19,v20,v21,v22,v23,v25,hhi_layout,origin_seed)",
         "seed_storage_lookup(v19,v20,v21,v22,v23,v25,v26,origin_seed)", (0, 13, 1)),
        ("lost-layout-with-implicit-seed",
         "loop(v19,v20,v21,v22,v23,v25,hhi_layout,v26)",
         "loop(v19,v20,v21,v22,v23,v25,v26,v26)", (0, 0, 0)),
    ):
        assert new.count(find) == 1
        mutant = new.replace(find, replacement, 1)
        assert execute(mutant, state, True)["arguments"][:-1] != execute(old, state, False)["arguments"]
        mutations.append(dict(name=name, detected=True))
    base = (HERE / "BASE_SOURCE.py").read_text()
    actual = (HERE / "SOURCE.py").read_text()
    edits = [
        ("complex_seed_alias_source_r51_v1", "full35_seed_alias_source_r51_v1"),
        ("PASS_COMPLEX_SEED_ALIAS_SOURCE_ONLY", "PASS_FULL35_SEED_ALIAS_SOURCE_ONLY"),
        ("FAIL_COMPLEX_SEED_ALIAS_SOURCE_ONLY", "FAIL_FULL35_SEED_ALIAS_SOURCE_ONLY"),
        ("heptatorch.complex-seed-alias.source.v1", "heptatorch.full35-seed-alias.source.v1"),
        ("heptatorch.complex-seed-alias.index.v1", "heptatorch.full35-seed-alias.index.v1"),
        ("current_complex_seed_alias_r51_v1", "current_full35_seed_alias_r51_v1"),
    ]
    transformed = base
    for before, after in edits:
        assert before in transformed
        transformed = transformed.replace(before, after)
    assert transformed == actual
    for before, after in reversed(edits):
        transformed = transformed.replace(after, before)
    assert transformed == base
    report = dict(schema="heptatorch.full35-seed-alias.initializer-proof.v1",
                  status="PASS_EXACT_HIGH_RANK_INITIAL_LAYOUT_AND_CONTROLLER_RELATION",
                  function_before=row["before"], function_after=row["after"],
                  initializer_states=len(witnesses), witnesses=witnesses, mutations=mutations,
                  exact_controller_forward_inverse=True, controller_edits=[dict(before=a, after=b) for a, b in edits],
                  full35_layout_preserved=True, public_seed_storage_added_independently=True,
                  native_executed=False, native_Owner_validated=False)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], states=len(witnesses), mutations=len(mutations)), sort_keys=True))


if __name__ == "__main__":
    main()

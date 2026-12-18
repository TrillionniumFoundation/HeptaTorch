#!/usr/bin/env python3
"""Apply the complete MSE direct-rank correction to common3692 without replacing other bodies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
PREVIOUS = dict(bytes=11877005, sha256="dc5e18abb348e81a22c59872f10e4794fb6fbc335262ab6be7ab55647b7ebde1")
PREVIOUS_PROOF = dict(bytes=418244, sha256="7390e755eebe7d29b8a2f224261f2b0dc25dcb7aef133883aa2268746d67cb22")
PREVIOUS_LOCK = dict(bytes=37534, sha256="1beb227341f389064b1ac131f3f8f5673adc7e54a965c85ce1b59d93ace71bc3")
MSE_V5_LOCK = dict(bytes=22084, sha256="a9bfd85e0a670ac16aa1416ed97271165911da7ac473d511c59b19958d72e71f")
TOP = {"compose.py", "composition.json", "README.md"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link complete input: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete input: " + str(path))
    return raw


def module(path, label):
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def encode(doc):
    return (json.dumps(doc, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete output readback: " + str(path))
    return pin(raw)


def save(path, doc):
    return write(path, encode(doc))


def source_inputs():
    inputs = {"source-lock.json": read(HERE / "source-lock.json")}
    lock = json.loads(inputs["source-lock.json"])
    need(set(lock) == {"schema", "files"} and
         lock["schema"] == "heptatorch.combined-core3692.source-lock.v6", "exact successor source lock")
    names = {str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(names == set(lock["files"]) | {"source-lock.json"} and len(names) == 353,
         "complete closed353-file source population")
    for name, wanted in lock["files"].items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "ordinary relative source name")
        inputs[name] = read(HERE / name)
        need(pin(inputs[name]) == wanted, "complete source input: " + name)
    expected = set(TOP) | {"source-lock.json"}
    for prefix, identity, count in (
        ("basis-core3692/", PREVIOUS_LOCK, 216),
        ("basis-mse3619-v5/", MSE_V5_LOCK, 133),
    ):
        raw = inputs[prefix + "source-lock.json"]
        need(pin(raw) == identity, "complete unchanged donor lock: " + prefix)
        locked = json.loads(raw)["files"]
        donor_names = {prefix + n for n in locked} | {prefix + "source-lock.json"}
        need(len(donor_names) == count, "entire donor source population")
        for name, wanted in locked.items():
            need(pin(inputs[prefix + name]) == wanted, "entire donor bytes: " + prefix + name)
        expected |= donor_names
    need(names == expected, "exact two donor packages and no extra source files")
    original_mse = json.loads(inputs["basis-core3692/basis-mse3619/source-lock.json"])["files"]
    for name in set(original_mse) | {"source-lock.json"}:
        need(inputs["basis-core3692/basis-mse3619/" + name] ==
             inputs["basis-mse3619-v5/basis-v4/" + name],
             "both complete original MSEv4 captures agree: " + name)
    return inputs


def compose(parent, output):
    inputs = source_inputs()
    original = read(parent)
    need(pin(original) == PARENT, "whole Saved3595 parent")
    output = Path(output)
    resolved = output.resolve()
    need(resolved != HERE and HERE not in resolved.parents, "output outside frozen source package")
    output.mkdir(parents=True, exist_ok=False)
    previous = module(HERE / "basis-core3692/compose.py", "core3692_v6_previous")
    old, oldproof = previous.compose(parent, output / "previous-core3692")
    need(pin(old) == PREVIOUS and oldproof["source"] == PREVIOUS and
         oldproof["status"] == "PASS_COMPLETE_CORE3692_SOURCE_ONLY" and oldproof["functions"] == 3692 and
         oldproof["whole_parent_byte_inverse"] and oldproof["all_inputs_unchanged"] and
         oldproof["complete_original_common_composer_executed"] and
         oldproof["complete_original_L1_composer_executed"] and
         oldproof["complete_original_MSE_composer_executed"] and
         oldproof["all_original_source_controls_reexecuted"] and
         len(oldproof["negative_controls"]) == 5 and
         all(row["status"] == "REJECTED" for row in oldproof["negative_controls"]),
         "complete original common3692 gate and all inherited gates")
    oldproof_pin = save(output / "previous-core3692/source-admission.json", oldproof)
    need(oldproof_pin == PREVIOUS_PROOF, "complete original418244-byte common proof unchanged")
    mse = module(HERE / "basis-mse3619-v5/compose.py", "core3692_v6_mse_rank")
    new_mse, mseproof = mse.compose(output / "previous-core3692/l1_3602/aggregate.hepta",
                                   output / "mse3619-v5")
    mseproof_pin = save(output / "mse3619-v5/source-admission.json", mseproof)
    need(mseproof["status"] == "PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY" and
         mseproof["functions"] == 3619 and mseproof["unchanged_previous_functions"] == 3618 and
         mseproof["complete_v4_source_proof"] == oldproof["complete_MSE_source_proof"] and
         mseproof["v4_source_proof_identity"] == oldproof["MSE_proof_identity"] and
         mseproof["all_original_source_controls_reexecuted"] and
         mseproof["original_source_control_count"] == 18 and
         mseproof["whole_previous_v4_source_inverse"] and
         mseproof["whole_gradient_direct_body_inverse"] and len(mseproof["negative_controls"]) == 4 and
         all(row["status"] == "REJECTED" for row in mseproof["negative_controls"]),
         "entire standalone MSEv5 gate and exact shared v4 proof")
    basis = HERE / "basis-mse3619-v5/basis-v4/basis-core3617"
    C = module(basis / "basis-call-checker.py", "core3692_v6_calls")
    S = module(basis / "basis-source-checker.py", "core3692_v6_source")
    A = module(basis / "basis-ssa-slot-checker.py", "core3692_v6_ssa")
    B = module(basis / "basis-dense-builder.py", "core3692_v6_dense")
    base = C.functions(old.decode())
    donor = C.functions(new_mse.decode())
    before = inputs["basis-mse3619-v5/gradient_direct.before.hepta"]
    after = inputs["basis-mse3619-v5/gradient_direct.hepta"]
    record = json.loads(inputs["composition.json"])
    need(base["gradient_direct"].encode() == before and
         donor["gradient_direct"].encode() == after and
         record["previous_source"] == PREVIOUS and record["previous_proof"] == PREVIOUS_PROOF and
         record["previous_body"] == pin(before) and record["derived_body"] == pin(after) and
         record["changed_functions"] == ["gradient_direct"] and record["added_functions"] == [],
         "one exact complete rank replacement from the executed standalone gate")
    mse.rank_contract(after, after)
    need(old.count(before) == 1, "one original complete direct-gradient function")
    candidate = old.replace(before, after, 1)
    need(len(candidate) == record["expected_source_bytes"] == 11877133 and
         candidate.count(after) == 1 and candidate.replace(after, before, 1) == old,
         "entire previous common source inverse")
    current = C.functions(candidate.decode())
    need(len(current) == 3692 and set(current) == set(base) and
         {n for n in base if current[n] != base[n]} == {"gradient_direct"} and
         all(current[n] == base[n] for n in base if n != "gradient_direct"),
         "all3691 other complete current functions unchanged")
    prior_inputs = previous.source_inputs()
    common = read(output / "previous-core3692/common3675/aggregate.hepta")
    sources = previous.common_ancestors(prior_inputs, original, common, C)
    for name, relative in (
        ("mse3608", "basis3608/aggregate.hepta"),
        ("mse_core3617", "core3617/aggregate.hepta"),
        ("mse_hooked3619", "hooked3619/aggregate.hepta"),
        ("mse3619", "aggregate.hepta"),
    ):
        sources[name] = read(output / "previous-core3692/mse3619" / relative)
    need(len(sources) == 15, "complete previous15 source ancestors")
    previous_rows = {r["name"]: (r["source"], r["functions"])
                     for r in oldproof["all_fifteen_whole_source_inverses"]}
    need(set(previous_rows) == set(sources) and all(previous_rows[name] ==
         (pin(raw), len(C.functions(raw.decode()))) for name, raw in sources.items()),
         "all15 previous complete source pins reproduced independently")
    sources["previous_core3692"] = old
    sources["mse3619_v5"] = new_mse
    inverses = [mse.whole_inverse(candidate, current, raw, C, name)
                for name, raw in sources.items()]
    need(len(inverses) == 17 and all(r["complete_byte_inverse"] for r in inverses),
         "all17 direct whole-source byte inverses executed")
    dense = B.parse_source(candidate)
    need(dense["functions"] == 3692 and
         {n: body.decode() for n, body in dense["definitions"].items()} == current,
         "original strict parser consumes every combined-source byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "original SSA ceiling: " + name)
        highest = max(highest, slot)
    calls = C.check_calls(base, current)
    controls = []

    def reject(name, callback):
        try:
            callback()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupted combined rank source admitted: " + name)

    reject("removed_parent_rank_predicate", lambda: mse.rank_contract(before, after))
    bypass = after.replace(b"branch mh42 overlap(", b"branch mh32 overlap(", 1)
    need(bypass != after, "real combined rank-bypass mutation")
    reject("rank_branch_bypassed", lambda: mse.rank_contract(bypass, after))
    wrong = dict(current)
    wrong["gradient_direct"] = wrong["gradient_direct"].replace(
        'call(count_s,mh28) {"function":"getw"}',
        'call(count_s) {"function":"getw"}', 1)
    need(wrong != current, "real combined parent-rank ABI mutation")
    reject("parent_rank_read_wrong_ABI", lambda: C.check_calls(base, wrong))
    reject("duplicate_gradient_direct", lambda: B.parse_source(candidate + after))
    need(len(controls) == 4 and all(r["status"] == "REJECTED" for r in controls),
         "all four combined rank controls rejected")
    original_mse_names = set(oldproof["all22_MSE_body_identities"])
    need(len(original_mse_names) == 22 and
         all(current[n] == donor[n] for n in original_mse_names),
         "all22 complete MSE bodies equal the corrected standalone donor")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw, "every frozen complete source input unchanged")
    need(read(parent) == original, "whole original Saved3595 parent unchanged")
    write(output / "aggregate.hepta", candidate)
    proof = dict(
        schema="heptatorch.combined-core3692.source.v6",
        status="PASS_COMPLETE_CORE3692_DIRECT_RANK_SOURCE_ONLY",
        parent=PARENT, previous_source=PREVIOUS, source=pin(candidate), functions=3692,
        standalone_MSE=pin(new_mse), changed_functions=["gradient_direct"], added_functions=[],
        unchanged_previous_functions=3691, whole_previous_core_source_inverse=True,
        whole_gradient_direct_body_inverse=True,
        complete_previous_core_source_proof=oldproof,
        previous_core_source_proof_identity=oldproof_pin,
        complete_MSE_v5_source_proof=mseproof, MSE_v5_source_proof_identity=mseproof_pin,
        complete_original_common_composer_executed=True,
        complete_original_MSE_v5_composer_executed=True,
        complete_349_donor_source_files_unchanged=True,
        all_original_source_controls_reexecuted=True,
        all_seventeen_whole_source_inverses=inverses, whole_parent_byte_inverse=True,
        rank_guard=mseproof["rank_guard"], complete_rank_edit_inverse=mseproof["complete_rank_edit_inverse"],
        all22_MSE_body_identities={n: pin(current[n].encode()) for n in sorted(original_mse_names)},
        all40_Adagrad_bodies_unchanged=True, all16_RMSprop_math_bodies_unchanged=True,
        both_common_NaN_corrections_unchanged=True, all_corrected_ND_math_bodies_unchanged=True,
        all_cumsum_and_public_metadata_bodies_unchanged=True,
        old_non_MSE_gradient_fallback_unchanged=True,
        explicit_MSE_edge_slots=[0, 1], same_parent_edges_preserved=True,
        public_MSE_opcode=60121, MSE_graph_tags=[63280, 63281, 63282],
        negative_controls=controls, complete_call_ABI_and_DAG=calls,
        dense_envelope={name: dense[name] for name in ("functions", "blocks", "instructions")},
        highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        source_inputs={name: pin(raw) for name, raw in sorted(inputs.items())},
        all_inputs_unchanged=True, source_inputs_only=True,
        native_compilation_executed=False, fixed_torch_reference_executed=False,
        numerical_tests_executed=False, numerical_qualification_transferred=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False,
        original_link_and_numerical_failure_evidence_retained=True,
    )
    return candidate, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, proof = compose(args.parent, args.output)
    proof_pin = save(args.output / "source-admission.json", proof)
    print(json.dumps(dict(status=proof["status"], source=pin(raw), functions=3692,
                         previous_proof=proof["previous_core_source_proof_identity"],
                         unchanged_functions=3691, complete_source_inverses=17,
                         standalone_MSE=proof["standalone_MSE"], source_proof=proof_pin)), flush=True)


if __name__ == "__main__":
    main()

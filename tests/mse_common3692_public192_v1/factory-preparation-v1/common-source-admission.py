#!/usr/bin/env python3
"""Admit freshly generated3692 proof and physically rejoin every complete predecessor proof.

The frozen Mac proof is only a source-verifier fixture. The production entry reads
the fresh source phase, full physical outputs, and all353 actual source inputs.
It returns the full original3675 proof to the unchanged original builder gate.
"""
import hashlib
import json
from pathlib import Path
import stat

SOURCE = dict(bytes=11877133, sha256="24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3")
PROOF = dict(bytes=691935, sha256="4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870")
PARENT = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
PREVIOUS = dict(bytes=11877005, sha256="dc5e18abb348e81a22c59872f10e4794fb6fbc335262ab6be7ab55647b7ebde1")
PREVIOUS_PROOF = dict(bytes=418244, sha256="7390e755eebe7d29b8a2f224261f2b0dc25dcb7aef133883aa2268746d67cb22")
COMMON = dict(bytes=11825347, sha256="35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06")
COMMON_PROOF = dict(bytes=211272, sha256="edaa5bf4fbbab9306cb4945c9329951499b60010b978a3f2e5c818320712b5a6")
MSE = dict(bytes=11677464, sha256="5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae")
MSE_PROOF = dict(bytes=117308, sha256="bedb43be59e786c76ba7f8979ab4a5a29167a27b4695e790b2ffc1fc92e4b87b")
MSE_OLD_PROOF = dict(bytes=82538, sha256="b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa")
RANK_BEFORE = dict(bytes=2792, sha256="45ee76cbaa6a9a7f08d5cdc07f7b5ec9efee205010f1d183624897aa5420fe12")
RANK_AFTER = dict(bytes=2920, sha256="f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf")
ANCESTORS = {
  "saved3595": {
    "functions": 3595,
    "source": {
      "bytes": 11610531,
      "sha256": "44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"
    }
  },
  "nan": {
    "functions": 3595,
    "source": {
      "bytes": 11610551,
      "sha256": "8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247"
    }
  },
  "nd": {
    "functions": 3613,
    "source": {
      "bytes": 11667462,
      "sha256": "1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682"
    }
  },
  "l1": {
    "functions": 3602,
    "source": {
      "bytes": 11625678,
      "sha256": "7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00"
    }
  },
  "adagrad": {
    "functions": 3633,
    "source": {
      "bytes": 11718419,
      "sha256": "de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577"
    }
  },
  "cumsum": {
    "functions": 3604,
    "source": {
      "bytes": 11631346,
      "sha256": "6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940"
    }
  },
  "metadata": {
    "functions": 3607,
    "source": {
      "bytes": 11633942,
      "sha256": "b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed"
    }
  },
  "prior_core3646": {
    "functions": 3646,
    "source": {
      "bytes": 11747550,
      "sha256": "01ea7d64bb424bd1b3728f1c5b569428f2f0c5de6a47b797aa5529d1a33f2641"
    }
  },
  "prior_core3670": {
    "functions": 3670,
    "source": {
      "bytes": 11813908,
      "sha256": "a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5"
    }
  },
  "nd_logmath3618": {
    "functions": 3618,
    "source": {
      "bytes": 11678901,
      "sha256": "a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b"
    }
  },
  "common3675": {
    "functions": 3675,
    "source": {
      "bytes": 11825347,
      "sha256": "35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"
    }
  },
  "mse3608": {
    "functions": 3608,
    "source": {
      "bytes": 11638206,
      "sha256": "99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b"
    }
  },
  "mse_core3617": {
    "functions": 3617,
    "source": {
      "bytes": 11670633,
      "sha256": "e16b76e77da0d0c11f6b7452325da704a50c995fb5dc5b2805420beab651b707"
    }
  },
  "mse_hooked3619": {
    "functions": 3619,
    "source": {
      "bytes": 11677305,
      "sha256": "e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195"
    }
  },
  "mse3619": {
    "functions": 3619,
    "source": {
      "bytes": 11677336,
      "sha256": "6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"
    }
  },
  "previous_core3692": {
    "functions": 3692,
    "source": {
      "bytes": 11877005,
      "sha256": "dc5e18abb348e81a22c59872f10e4794fb6fbc335262ab6be7ab55647b7ebde1"
    }
  },
  "mse3619_v5": {
    "functions": 3619,
    "source": {
      "bytes": 11677464,
      "sha256": "5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae"
    }
  }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete input: " + str(path))
    return raw


def all_true(value, keys, message):
    need(all(value[k] is True for k in keys), message)


def all_false(value, keys, message):
    need(all(value[k] is False for k in keys), message)


def rejected(rows, count, message):
    need(len(rows) == count and len({row["name"] for row in rows}) == count and
         all(row["status"] == "REJECTED" and row["error"] for row in rows), message)


def validate(document):
    """Pure semantic checker; production additionally pins all complete raw bytes."""
    d = document
    need(d["schema"] == "heptatorch.combined-core3692.source.v6" and
         d["status"] == "PASS_COMPLETE_CORE3692_DIRECT_RANK_SOURCE_ONLY" and
         d["source"] == SOURCE and d["parent"] == PARENT and d["previous_source"] == PREVIOUS and
         d["standalone_MSE"] == MSE and d["functions"] == 3692 and
         d["changed_functions"] == ["gradient_direct"] and d["added_functions"] == [] and
         d["unchanged_previous_functions"] == 3691, "new complete3692 source identity and single whole-body edit")
    all_true(d, ("whole_previous_core_source_inverse", "whole_gradient_direct_body_inverse",
        "whole_parent_byte_inverse", "complete_original_common_composer_executed",
        "complete_original_MSE_v5_composer_executed", "complete_349_donor_source_files_unchanged",
        "all_original_source_controls_reexecuted", "all_inputs_unchanged", "source_inputs_only",
        "all40_Adagrad_bodies_unchanged", "all16_RMSprop_math_bodies_unchanged",
        "both_common_NaN_corrections_unchanged", "all_corrected_ND_math_bodies_unchanged",
        "all_cumsum_and_public_metadata_bodies_unchanged", "old_non_MSE_gradient_fallback_unchanged",
        "same_parent_edges_preserved", "original_link_and_numerical_failure_evidence_retained"),
        "complete original source gates and all other public APIs preserved")
    all_false(d, ("native_compilation_executed", "fixed_torch_reference_executed", "numerical_tests_executed",
        "numerical_qualification_transferred", "old14_field_Owner_qualification_complete",
        "full_PyTorch_rewrite_complete"), "source proof cannot confer native or numerical qualification")
    need(d["highest_SSA_slot"] <= 2047 and d["original_SSA_ceiling"] == 2047 and
         d["original_max_block_arguments"] == 16 and d["dense_envelope"]["functions"] == 3692 and
         d["complete_call_ABI_and_DAG"] and d["public_MSE_opcode"] == 60121 and
         d["MSE_graph_tags"] == [63280, 63281, 63282] and d["explicit_MSE_edge_slots"] == [0, 1],
         "original complete ABI/DAG/SSA and two-edge MSE contract")
    rows = d["all_seventeen_whole_source_inverses"]
    need(len(rows) == 17 and len({r["name"] for r in rows}) == 17 and
         {r["name"]: dict(functions=r["functions"], source=r["source"]) for r in rows} == ANCESTORS and
         all(r["complete_byte_inverse"] is True for r in rows), "all17 complete exact whole-source ancestors")
    rank = d["rank_guard"]
    inverse = d["complete_rank_edit_inverse"]
    need(rank["function"] == "gradient_direct" and rank["previous_body"] == RANK_BEFORE and
         rank["derived_body"] == RANK_AFTER and rank["comparison"] == "parent_rank == count_rank" and
         rank["conjunction"] == "numel_equal AND rank_equal" and rank["branch_predicate"] == "mh42" and
         rank["added_instructions"] == 3 and rank["old_nonoverlap_and_ND_fallback_unchanged"] is True and
         inverse["entire_original_function_inverse"] is True and
         inverse["old_nonoverlap_and_ND_fallback_unchanged"] is True and
         inverse["original"] == RANK_BEFORE and inverse["derived"] == RANK_AFTER and
         len(inverse["edits"]) == 1 and inverse["edits"][0]["count"] == 1,
         "entire rank predicate and old nonoverlap/ND path")
    need(len(d["all22_MSE_body_identities"]) == 22 and
         d["all22_MSE_body_identities"]["gradient_direct"] == RANK_AFTER,
         "all22 complete actual MSE bodies and corrected gradient")
    rejected(d["negative_controls"], 4, "all4 actual new rank corruption controls")
    need(len(d["source_inputs"]) == 353, "all353 source inputs")
    old = d["complete_previous_core_source_proof"]
    mse = d["complete_MSE_v5_source_proof"]
    need(d["previous_core_source_proof_identity"] == PREVIOUS_PROOF and pin(encode(old)) == PREVIOUS_PROOF and
         d["MSE_v5_source_proof_identity"] == MSE_PROOF and pin(encode(mse)) == MSE_PROOF,
         "both entire embedded predecessor proofs")
    need(old["schema"] == "heptatorch.combined-core3692.source.v5" and
         old["status"] == "PASS_COMPLETE_CORE3692_SOURCE_ONLY" and old["source"] == PREVIOUS and
         old["parent"] == PARENT and old["previous_common_core"] == COMMON and old["functions"] == 3692 and
         len(old["new_added_functions"]) == 17 and
         set(old["new_replaced_functions"]) == {"command", "gradient_direct", "record_body",
                                               "incoming_describe", "partial_apply_node"} and
         old["unchanged_common_functions"] == 3670 and old["unchanged_Saved3595_functions"] == 3574,
         "entire original3692 composition")
    all_true(old, ("whole_parent_byte_inverse", "whole_record_body_single_edit_inverse",
        "complete_original_common_composer_executed", "complete_original_L1_composer_executed",
        "complete_original_MSE_composer_executed", "complete_209_frozen_donor_files_unchanged",
        "all_original_source_controls_reexecuted", "all28_MSE_contribution_dependencies_unchanged",
        "all40_Adagrad_bodies_unchanged", "all16_RMSprop_math_bodies_unchanged",
        "both_common_NaN_corrections_unchanged", "all_corrected_ND_math_bodies_unchanged", "all_inputs_unchanged"),
        "entire original3692 source proof predicates")
    need(len(old["all_fifteen_whole_source_inverses"]) == 15 and
         all(r["complete_byte_inverse"] is True for r in old["all_fifteen_whole_source_inverses"]) and
         len(old["complete_four_common_fallback_inverses"]) == 4 and
         all(r["complete_common_inverse"] is True for r in old["complete_four_common_fallback_inverses"].values()),
         "all15 prior whole-source inverses and four unchanged common fallbacks")
    rejected(old["negative_controls"], 5, "all5 original common3692 negative controls")
    need(mse["schema"] == "heptatorch.mse-native-node3619.source.v5" and
         mse["status"] == "PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY" and mse["source"] == MSE and
         mse["functions"] == 3619 and mse["unchanged_previous_functions"] == 3618 and
         mse["changed_functions"] == ["gradient_direct"] and mse["added_functions"] == [] and
         mse["complete_rank_edit_inverse"] == inverse and mse["rank_guard"] == rank,
         "complete separately reproduced MSEv5 rank correction")
    all_true(mse, ("whole_gradient_direct_body_inverse", "whole_previous_v4_source_inverse",
        "complete_original_v4_composer_executed", "all_original_source_controls_reexecuted",
        "all_inputs_unchanged", "original_public_wire_and_numeric_rules_unchanged",
        "original_six_difference_history_retained", "same_parent_edges_preserved",
        "actual_reduced_scalar_data_capacity"), "all standalone MSEv5 gates")
    need(len(mse["all_five_whole_source_inverses"]) == 5 and
         all(r["complete_byte_inverse"] is True for r in mse["all_five_whole_source_inverses"]) and
         mse["original_source_control_count"] == 18 and
         mse["original_source_control_groups"] == [
             dict(name="v4", count=3, all_rejected=True),
             dict(name="original3608", count=3, all_rejected=True),
             dict(name="core3617", count=3, all_rejected=True),
             dict(name="capacity", count=4, all_rejected=True),
             dict(name="contribution_hooks3619", count=5, all_rejected=True)],
         "all5 MSE source inverses and all18 inherited source controls")
    rejected(mse["negative_controls"], 4, "all4 standalone MSE rank corruption controls")
    for entry in (old, mse):
        all_false(entry, ("native_compilation_executed", "fixed_torch_reference_executed",
            "numerical_tests_executed", "numerical_qualification_transferred",
            "old14_field_Owner_qualification_complete", "full_PyTorch_rewrite_complete"),
            "no qualification transfer from either source donor")
    old_mse = old["complete_MSE_source_proof"]
    need(old_mse == mse["complete_v4_source_proof"] and
         old["MSE_proof_identity"] == MSE_OLD_PROOF and mse["v4_source_proof_identity"] == MSE_OLD_PROOF and
         pin(encode(old_mse)) == MSE_OLD_PROOF, "entire82538-byte original MSE proof preserved twice")
    common = old["complete_common_source_proof"]
    need(old["common_proof_identity"] == COMMON_PROOF and pin(encode(common)) == COMMON_PROOF and
         common["source"] == COMMON and common["functions"] == 3675 and
         common["status"] == "PASS_COMPLETE_CORE3675_SOURCE_ONLY",
         "entire original3675 proof returned to its unchanged full builder gate")
    return common


def admit(output, source_root, capture):
    output, source_root = Path(output), Path(source_root)
    raw = capture(output / "source-admission.json", PROOF)
    document = json.loads(raw)
    need(encode(document) == raw, "complete canonical fresh source proof")
    common = validate(document)
    capture(output / "aggregate.hepta", SOURCE)
    lock_raw = capture(source_root / "source-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.combined-core3692.source-lock.v6",
         "actual new source-lock schema")
    expected = {**lock["files"], "source-lock.json": pin(lock_raw)}
    names = {p.relative_to(source_root).as_posix() for p in source_root.rglob("*") if p.is_file()}
    need(len(expected) == 353 and names == set(expected) and document["source_inputs"] == expected,
         "all353 physical source files exactly equal the actual source proof")
    for name, wanted in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "ordinary complete source name")
        capture(source_root / relative, wanted)
    old = document["complete_previous_core_source_proof"]
    mse = document["complete_MSE_v5_source_proof"]
    physical_proofs = {}
    for relative, wanted, value in (
        ("previous-core3692/source-admission.json", PREVIOUS_PROOF, old),
        ("previous-core3692/common3675/source-admission.json", COMMON_PROOF, common),
        ("previous-core3692/mse3619/source-admission.json", MSE_OLD_PROOF, old["complete_MSE_source_proof"]),
        ("previous-core3692/l1_3602/source-admission.json", pin(encode(old["complete_L1_source_proof"])),
         old["complete_L1_source_proof"]),
        ("mse3619-v5/source-admission.json", MSE_PROOF, mse),
    ):
        complete = capture(output / relative, wanted)
        need(complete == encode(value), "physical full predecessor proof equals embedded original: " + relative)
        physical_proofs[relative] = wanted
    for relative, wanted in (
        ("previous-core3692/aggregate.hepta", PREVIOUS),
        ("previous-core3692/common3675/aggregate.hepta", COMMON),
        ("previous-core3692/mse3619/aggregate.hepta", ANCESTORS["mse3619"]["source"]),
        ("previous-core3692/l1_3602/aggregate.hepta", ANCESTORS["l1"]["source"]),
        ("mse3619-v5/aggregate.hepta", MSE),
    ):
        capture(output / relative, wanted)
    report = dict(schema="heptatorch.core3692.complete-build-source-admission.v6",
        status="PASS_COMPLETE_FRESH3692_AND_ALL_ORIGINAL_SOURCE_PROOFS",
        source=SOURCE, source_proof=PROOF, source_inputs=expected,
        physical_predecessor_proofs=physical_proofs, whole_original3675_proof=COMMON_PROOF,
        all353_inputs_reread=True, all17_whole_source_inverses=True,
        original3675_builder_gate_still_required=True, partition_and_unit_counts_not_inherited=True,
        actual_new_native_built=False, numerical_qualification_transferred=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False)
    return common, report

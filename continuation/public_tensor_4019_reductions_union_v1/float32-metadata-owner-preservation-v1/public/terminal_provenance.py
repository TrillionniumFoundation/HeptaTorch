"""Exact Owner terminal provenance and finite CPython source-only controls.

The dictionary fixtures here exercise provenance admission only. They are not
Owner bytes, native execution, numerical tests, or lifecycle replacements.
"""
import copy
from pathlib import Path


def verify_owner_successor_provenance(base, terminal, proof, profile):
    expected = {"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta","blob_sha":"00ea4f1eae4724c56de25c64774f6ed63fc43bb0","bytes":49592,"sha256":"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"737e48f1449c8499f2ccc926f09e4f25c0234c32","bytes":62485,"sha256":"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"746b217187595d54a2db4aa83a940e3bdd0d7f5b","bytes":153001,"sha256":"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8"}}
    profiles = {"public4019-float32-metadata-owner-candidate-v1":"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1","float32-metadata-owner-original-core-suites-v1":"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"}
    base.need(type(profile) is str and profile in profiles,
              "one explicitly fixed current Owner successor profile")
    base.need(type(terminal) is dict and type(proof) is dict,
              "complete terminal and independently admitted build proof")
    base.need(terminal.get("owner_successor_profile") == profile
              and proof.get("schema") == profiles[profile]
              and proof.get("status") == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
              and terminal.get("original_Owner_source_unchanged") is False
              and proof.get("original_Owner_source_unchanged") is False
              and proof.get("exact_owner_successor_verified") is True
              and proof.get("all63_predecessor_non_owner_units_unchanged") is True
              and terminal.get("complete_original_build_readback") == proof,
              "exact current profile and full terminal/build Owner provenance join")
    for field, terminal_field in (("owner_source", "owner_successor_source"),
                                  ("owner_component", "owner_successor_component"),
                                  ("complete_unit_inputs", "owner_successor_complete_units")):
        base.need(proof.get(field) == terminal.get(terminal_field) == expected[field],
                  "full path/blob/bytes/SHA Owner successor provenance " + field)
    return True


def run_controls(base, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    expected = {"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta","blob_sha":"00ea4f1eae4724c56de25c64774f6ed63fc43bb0","bytes":49592,"sha256":"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"737e48f1449c8499f2ccc926f09e4f25c0234c32","bytes":62485,"sha256":"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"746b217187595d54a2db4aa83a940e3bdd0d7f5b","bytes":153001,"sha256":"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8"}}
    profiles = {"public4019-float32-metadata-owner-candidate-v1":"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1","float32-metadata-owner-original-core-suites-v1":"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"}
    rows = []
    def sample(profile):
        proof = dict(schema=profiles[profile],
                     status="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION",
                     original_Owner_source_unchanged=False,
                     exact_owner_successor_verified=True,
                     all63_predecessor_non_owner_units_unchanged=True,
                     **copy.deepcopy(expected))
        terminal = dict(owner_successor_profile=profile,
                        original_Owner_source_unchanged=False,
                        owner_successor_source=copy.deepcopy(expected["owner_source"]),
                        owner_successor_component=copy.deepcopy(expected["owner_component"]),
                        owner_successor_complete_units=copy.deepcopy(expected["complete_unit_inputs"]),
                        complete_original_build_readback=copy.deepcopy(proof))
        return terminal, proof
    for profile in profiles:
        terminal, proof = sample(profile)
        base.need(verify_owner_successor_provenance(base, terminal, proof, profile) is True,
                  "actual complete fixed provenance function accepts its source fixture")
        rows.append(dict(name="positive-" + profile, outcome="ACCEPTED_EXPECTED_CURRENT_PROFILE",
                         expected_acceptance=True, complete_terminal_fixture=terminal,
                         complete_proof_fixture=proof, status="PASS"))
    profile = "public4019-float32-metadata-owner-candidate-v1"
    mutations = [
        ("previous-profile-rejected", "terminal", "owner_successor_profile", "f64-mean-avx2-order-union-candidate-v1"),
        ("arbitrary-profile-rejected", "argument", None, "unregistered-Owner-successor"),
        ("unchanged-Owner-terminal-claim-rejected", "terminal", "original_Owner_source_unchanged", True),
        ("unchanged-Owner-build-claim-rejected", "proof", "original_Owner_source_unchanged", True),
        ("unverified-Owner-successor-rejected", "proof", "exact_owner_successor_verified", False),
        ("changed-non-Owner-unit-claim-rejected", "proof", "all63_predecessor_non_owner_units_unchanged", False),
        ("old-native-admission-schema-rejected", "proof", "schema", "heptatorch.f64-mean-avx2-order-union.complete-candidate-native-admission.v1"),
        ("terminal-wrong-Owner-source-SHA-rejected", "terminal-pin", "owner_successor_source", ("sha256", "0" * 64)),
        ("terminal-wrong-Owner-component-blob-rejected", "terminal-pin", "owner_successor_component", ("blob_sha", "0" * 40)),
        ("terminal-wrong-complete-unit-bytes-rejected", "terminal-pin", "owner_successor_complete_units", ("bytes", expected["complete_unit_inputs"]["bytes"] + 1)),
        ("joined-but-unregistered-Owner-source-rejected", "joined-pin", "owner_source", ("path", "continuation/unregistered/owners.hepta")),
        ("terminal-identity-extra-field-rejected", "terminal-pin", "owner_successor_source", ("role", "Owner")),
    ]
    for name, scope, field, value in mutations:
        terminal, proof = sample(profile)
        selected_profile = profile
        if scope == "argument":
            selected_profile = value
        elif scope == "terminal":
            terminal[field] = value
        elif scope == "proof":
            proof[field] = value
            terminal["complete_original_build_readback"] = copy.deepcopy(proof)
        elif scope == "terminal-pin":
            terminal[field][value[0]] = value[1]
        elif scope == "joined-pin":
            proof[field][value[0]] = value[1]
            terminal["owner_successor_source"] = copy.deepcopy(proof[field])
            terminal["complete_original_build_readback"] = copy.deepcopy(proof)
        else:
            raise AssertionError("closed source control scope")
        try:
            verify_owner_successor_provenance(base, terminal, proof, selected_profile)
        except ValueError as error:
            rows.append(dict(name=name, outcome="REJECTED_EXPECTED_INVALID_PROVENANCE",
                             expected_acceptance=False, error=dict(type=type(error).__name__, message=str(error)),
                             complete_terminal_fixture=terminal, complete_proof_fixture=proof,
                             profile_argument=selected_profile, status="PASS"))
        else:
            raise ValueError("invalid Owner provenance accepted: " + name)
    base.need(len(rows) == 14 and len({row["name"] for row in rows}) == 14
              and sum(row["expected_acceptance"] for row in rows) == 2
              and all(row["status"] == "PASS" for row in rows),
              "two actual source positives and twelve exact Owner provenance refusals")
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.terminal-provenance-source-controls.v1",
                  status="PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY",
                  control_count=14, positive_count=2, rejection_count=12, controls=rows,
                  actual_CPython=True, explicit_source_dictionary_fixtures=True,
                  actual_Runtime_constructed=False, actual_Owner_constructed=False,
                  actual_native=False, actual_HIA_compiler=False, actual_Torch=False,
                  numerical_qualification_claimed=False, original_Owner_predicates_modified=False)
    fact = base.write(output / "source-report.json", report)
    saved, again = base.whole(output / "source-report.json")
    base.need(again == fact and base.encode(base.decode(saved)) == base.encode(report),
              "whole retained provenance source report and physical readback")
    return report, fact

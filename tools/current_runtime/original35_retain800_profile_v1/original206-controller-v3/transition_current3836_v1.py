#!/usr/bin/env python3
"""Complete current-source/canonical800 round trip; no numerical credit."""
import hashlib
import json
from pathlib import Path
import re

HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


CURRENT_HEADER = b'hia-asm.v1 hepta.hia.program.v8 combined_scalar67_leafview_ad3836_v1\n'
CURRENT_SOURCE = '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CURRENT_BYTES = 11423800

def source_header(raw):
    if raw.startswith(CURRENT_HEADER):
        need(len(raw) == CURRENT_BYTES and sha(raw) == CURRENT_SOURCE,
             "the additional envelope requires the complete admitted current source")
        return CURRENT_HEADER
    return HEADER


def bodies(raw, count=None):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(matches) == len(result) and raw == source_header(raw) + b"".join(result.values()),
         "the complete unique source envelope and every byte are required")
    need(count is None or len(result) == count, "declared complete function count differs")
    return result


def create(canonical, candidate, profile, component_admission):
    need(sha(canonical) == CANONICAL, "exact original canonical800 source")
    old, new = bodies(canonical, 800), bodies(candidate, profile["functions"])
    need(set(old) <= set(new), "the successor omits an original canonical function")
    need(sha(candidate) == profile["source_sha256"]
         and profile["units"] == 17 and len(profile["object_sha256"]) == 17,
         "explicit current source and all17 actual objects")
    need(component_admission["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and component_admission["source_sha256"] == sha(candidate)
         and component_admission["functions"] == len(new)
         and component_admission["whole_source_inverse_verified"] is True,
         "the current independently composed source admission is required")
    changed = {name for name in old if old[name] != new[name]}
    added = set(new) - set(old)
    shared = set(old) - changed
    delta = HEADER + b"".join(new[name] for name in new if name in changed | added)
    contract = {
        "schema": "heptatorch.canonical-current-complete-source-transition.v1",
        "canonical_source_sha256": CANONICAL, "source_sha256": sha(candidate),
        "canonical_functions": 800, "functions": len(new), "units": 17,
        "canonical_bytes": len(canonical), "source_bytes": len(candidate),
        "canonical_order": list(old), "candidate_order": list(new),
        "unchanged_functions": len(shared),
        "shared_body_sha256": {name: sha(old[name]) for name in sorted(shared)},
        "changed": {name: {
            "before_sha256": sha(old[name]), "before_bytes": len(old[name]),
            "after_sha256": sha(new[name]), "after_bytes": len(new[name]),
        } for name in sorted(changed)},
        "added": {name: {"sha256": sha(new[name]), "bytes": len(new[name])} for name in sorted(added)},
        "delta_sha256": sha(delta), "delta_functions": len(changed | added),
        "actual_build_profile": profile,
        "independent_component_admission": component_admission,
        "source_lineage_only": True, "numerical_qualification_transferred": False,
        "native_execution_performed": False, "full_pytorch_rewrite_complete": False,
    }
    restored, proof = restore(candidate, canonical, delta, contract)
    need(restored == canonical and proof["whole_round_trip_exact"], "complete source round trip")
    return contract, delta, proof


def restore(candidate, canonical, delta, contract):
    need(contract["schema"] == "heptatorch.canonical-current-complete-source-transition.v1"
         and contract["canonical_source_sha256"] == CANONICAL
         and contract["canonical_functions"] == 800
         and contract["source_lineage_only"] is True
         and contract["numerical_qualification_transferred"] is False,
         "explicit source-only canonical inheritance contract")
    need(sha(canonical) == CANONICAL and len(canonical) == contract["canonical_bytes"],
         "complete original canonical source identity")
    need(sha(candidate) == contract["source_sha256"] and len(candidate) == contract["source_bytes"],
         "complete actual successor source identity")
    need(sha(delta) == contract["delta_sha256"], "complete reviewed source delta")
    old, new = bodies(canonical, 800), bodies(candidate, contract["functions"])
    additions = bodies(delta, contract["delta_functions"])
    changed, added, shared = set(contract["changed"]), set(contract["added"]), set(contract["shared_body_sha256"])
    need(changed | shared == set(old) and not changed & shared and not added & set(old),
         "complete disjoint original function classification")
    need(set(new) == set(old) | added and set(additions) == changed | added,
         "complete successor and delta function classification")
    need(list(old) == contract["canonical_order"] and list(new) == contract["candidate_order"],
         "complete ordered source definitions")
    need(len(shared) == contract["unchanged_functions"], "unchanged function denominator")
    for name in shared:
        need(old[name] == new[name] and sha(old[name]) == contract["shared_body_sha256"][name],
             "unchanged original body: " + name)
    for name, row in contract["changed"].items():
        need(sha(old[name]) == row["before_sha256"] and len(old[name]) == row["before_bytes"]
             and sha(new[name]) == row["after_sha256"] and len(new[name]) == row["after_bytes"]
             and additions[name] == new[name], "complete declared rewrite: " + name)
    for name, row in contract["added"].items():
        need(sha(new[name]) == row["sha256"] and len(new[name]) == row["bytes"]
             and additions[name] == new[name], "complete declared new body: " + name)
    rebuilt = source_header(candidate) + b"".join(additions[name] if name in additions else old[name]
                                 for name in contract["candidate_order"])
    restored = HEADER + b"".join(old[name] if name in changed else new[name]
                                  for name in contract["canonical_order"])
    need(rebuilt == candidate and restored == canonical, "whole forward and inverse byte equality")
    return restored, {
        "schema": "heptatorch.canonical-current-to800-source-inverse.v1",
        "source_sha256": sha(candidate), "canonical_source_sha256": CANONICAL,
        "functions": len(new), "canonical_functions": 800,
        "changed_functions": sorted(changed), "added_functions": sorted(added),
        "unchanged_functions": len(shared),
        "source_contract_sha256": sha((json.dumps(contract, indent=2, sort_keys=True) + "\n").encode()),
        "delta_sha256": sha(delta), "whole_source_inverse_exact": True,
        "whole_round_trip_exact": True, "all_definitions_and_order_accounted_for": True,
        "source_lineage_only": True, "numerical_qualification_transferred": False,
        "native_execution_performed": False, "full_pytorch_rewrite_complete": False,
    }

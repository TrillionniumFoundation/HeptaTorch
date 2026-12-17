#!/usr/bin/env python3
"""Reject independent source, domain, side-effect and loop mutations."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--actual", required=True, type=Path)
    parser.add_argument("--canonical", required=True, type=Path)
    parser.add_argument("--partition", required=True, type=Path)
    parser.add_argument("--guard", required=True, type=Path)
    parser.add_argument("--domain", type=Path, default=HERE / "constructor_domain.py")
    parser.add_argument("--basis", type=Path, default=HERE)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    helper = load("_constructor_control_basis", args.basis / "original-project.py")
    domain = load("_constructor_control_domain", args.domain)
    partition = domain.load_partition(args.partition)
    guard = partition.load_guard(args.guard)
    actual = helper.parse_functions(args.actual.read_bytes(), 2831)
    historical = helper.parse_functions(args.canonical.read_bytes(), 800)
    profile = json.loads((args.basis / "profile.json").read_bytes())
    data = json.loads((args.basis / "source-contract.json").read_bytes())
    pins = json.loads(args.domain.with_name("constructor-domain-pins.json").read_bytes())
    names = tuple(data["constructor_names"])
    negative, positive = [], []

    def run(a=actual, h=historical, p=profile, n=names):
        return domain.semantic_domain(a, h, p["function_pins"], n, p, data,
                                      partition_path=args.partition, guard_path=args.guard)

    def rejected(label, function, semantic=False):
        try:
            function()
        except (ValueError, AssertionError) as exc:
            negative.append(dict(label=label, rejected=True, rejection=str(exc),
                                 direct_semantic_control=semantic))
        else:
            raise AssertionError("mutation was accepted: " + label)

    def mutate(name, before, after):
        result = dict(actual)
        assert result[name].count(before) == 1, name
        result[name] = result[name].replace(before, after, 1)
        return result

    selected, proof = run()
    assert len(selected) == 27 and proof["unchanged_whole_bodies"] == 24
    positive.append(dict(label="entire-actual2831-source-domain", admitted=True,
                         private_leaves=proof["private_base_domain"]["completed_leaves"]))
    assert proof["private_base_domain"]["ViewInfo_fields_640_648_656_664_assumed_zero"] is False
    assert proof["private_base_domain"]["all_original_ViewInfo_markers_allowed"] == [0, 1, 3]
    positive.append(dict(label="nonzero-original-ViewInfo-domain-preserved", admitted=True))
    bounds = []
    def addresses(value):
        if isinstance(value, dict):
            if value.get("symbol") == "complete-tagged-descriptor":
                bounds.append(value)
            for child in value.values():
                addresses(child)
        elif isinstance(value, list):
            for child in value:
                addresses(child)
    addresses(proof)
    assert bounds and any(x["offset"] == 0 and x["maximum"] == (1 << 64) - 1 - 672 for x in bounds)
    positive.append(dict(label="full-tagged-U64-descriptor-bounds", admitted=True))
    rejected("ordered20-constructor-domain", lambda: run(n=names[::-1]))
    p = copy.deepcopy(profile)
    p["function_pins"]["tnew"] = "0" * 64
    rejected("independent-original-profile-pin", lambda: run(p=p))
    h = dict(historical)
    h["graph_reset"] += b"\n"
    rejected("complete-historical-reset-body", lambda: run(h=h))
    a = dict(actual)
    a["tnew"] += b"\n"
    rejected("unchanged-constructor-body", lambda: run(a=a))
    a = dict(actual)
    a["rankn_previous_private_tensor"] += b"\n"
    rejected("complete-private-alias-body", lambda: run(a=a))
    a = mutate("to_view_base_node", b'"function":"rankn_adview_common_private_base"',
               b'"function":"private_tensor"')
    rejected("ViewInfo-private-call-target", lambda: run(a=a))
    # Direct checks deliberately bypass outer pins in this test only. These
    # mutations must fail because the semantic proof itself is violated.
    a = mutate("graph_reset", b"call(v6,v7)", b"call(v6,v6)")
    rejected("old-reset-argument-preservation", lambda: domain.reset_proof(a, historical, guard, partition), True)
    a = mutate("native_softmin_protocol_public_audit", b'  v70:u64 = const() {"value":1}\n',
               b'  v70:u64 = const() {"value":0}\n')
    rejected("scan-loop-progress", lambda: domain.reset_proof(a, historical, guard, partition), True)
    a = mutate("native_softmin_protocol_public_audit", b"compare.le(v24,v25)", b"compare.gt(v24,v25)")
    rejected("public-flag-domain-direction", lambda: domain.reset_proof(a, historical, guard, partition), True)
    a = mutate("native_softmin_protocol_public_audit", b'  v74:u64 = const() {"value":0}\n',
               b'  v74:u64 = const() {"value":1}\n')
    rejected("scan-terminal-result", lambda: domain.reset_proof(a, historical, guard, partition), True)
    a = mutate("rankn_adview_common_private_base", b'  v8:u64 = const() {"value":0}\n',
               b'  v8:u64 = const() {"value":1}\n')
    rejected("private-zero-result", lambda: domain.private_base_proof(a, guard, partition, pins), True)
    a = mutate("ua2019_private_tensor", b'  v5:u64 = const() {"value":4}\n',
               b'  v5:u64 = const() {"value":3}\n')
    rejected("original-rank4-must-remain-admitted", lambda: domain.private_base_proof(a, guard, partition, pins), True)
    a = mutate("u1542_rankn_adview_geometry_valid", b'"function":"dtype_width"', b'"function":"putw"')
    mp = dict(pins["geometry"], u1542_rankn_adview_geometry_valid=hashlib.sha256(a["u1542_rankn_adview_geometry_valid"]).hexdigest())
    rejected("unknown-mutating-geometry-callee", lambda: domain.read_only_geometry(a, guard, mp), True)
    a = mutate("u1542_rankn_adview_geometry_valid", b'  v446:u64 = const() {"value":0}\n',
               b'  v446:u64 = const() {"value":2}\n')
    mp = dict(pins["geometry"], u1542_rankn_adview_geometry_valid=hashlib.sha256(a["u1542_rankn_adview_geometry_valid"]).hexdigest())
    rejected("geometry-return-domain", lambda: domain.read_only_geometry(a, guard, mp), True)
    a = mutate("native_f32_empty_byte_offset_live", b'  one_e:u64 = const() {"value":1}\n',
               b'  one_e:u64 = const() {"value":0}\n')
    mp = dict(pins["geometry"], native_f32_empty_byte_offset_live=hashlib.sha256(a["native_f32_empty_byte_offset_live"]).hexdigest())
    rejected("empty-offset-loop-progress", lambda: domain.read_only_geometry(a, guard, mp), True)
    assert len(negative) == 15 and len(positive) == 3
    report = dict(status="PASS_CONSTRUCTOR27_SOURCE_CONTROLS", negative=negative, positive=positive,
                  negative_count=len(negative), positive_count=len(positive),
                  direct_semantic_negative_count=sum(x["direct_semantic_control"] for x in negative),
                  actual_source_modified=False, shared_guard_modified=False,
                  native_or_Torch_executed=False, numerical_qualification_transferred=False)
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(raw)
    print(json.dumps(dict(status=report["status"], negatives=len(negative), positives=len(positive),
                          bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

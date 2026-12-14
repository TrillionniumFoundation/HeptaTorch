#!/usr/bin/env python3
"""Independent negative controls for original resource source/domain admission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys


def evaluate(helper, source, canonical, fixture):
    relation = helper.verify_source(source,canonical)
    scope = helper.fixture_scope(fixture)
    actual, historical = helper.functions(source), helper.functions(canonical)
    rows = [
        ("public_rank_guard", "public_node", b'{"value":4}', b'{"value":3}'),
        ("peek_rank_guard", "scalar_peek_public", b'{"value":4}', b'{"value":3}'),
        ("retained_public_flag", "rankn_previous_public_node", b'compare.eq(public_count,v87)', b'compare.ne(public_count,v87)'),
        ("retained_peek_flag", "rankn_previous_scalar_peek_public", b'compare.eq(peek_public_count,v85)', b'compare.ne(peek_public_count,v85)'),
        ("public_decoder_original_one", "native_softmin_protocol_public_count", b'{"value":1}', b'{"value":2}'),
        ("new_Hold_branch", "so_audit_records", b'rn_geom_tag:u64 = const() {"value":4}', b'rn_geom_tag:u64 = const() {"value":3}'),
        ("ordinary_Hold_bound", "so_audit_records", b'rnoh_max:u64 = const() {"value":3}', b'rnoh_max:u64 = const() {"value":4}'),
        ("nested_read_address", "so_uget", b'{"value":139264}', b'{"value":0}'),
    ]
    controls = []
    for label, name, before, after in rows:
        changed = dict(actual)
        if before not in changed[name]:
            raise ValueError("missing actual mutation anchor: " + label)
        changed[name] = changed[name].replace(before,after,1)
        try:
            helper.source_relation(changed,historical)
        except (ValueError,AssertionError) as error:
            controls.append(dict(name=label,status="REJECTED",reason=str(error)))
        else:
            raise AssertionError("source mutation admitted: " + label)
    return relation, scope, controls


def physical_controls(helper, raw):
    baseline = helper.physical_domain(raw)
    q = lambda at: struct.unpack_from("<Q",raw,at)[0]
    data = helper.BASE+144+552*q(helper.BASE+16)
    node_at = next(data+(q(4096+8*(i>>8))&((1<<63)-1))+(i&255)*672
        for i in range(1,q(8)) if q(data+(q(4096+8*(i>>8))&((1<<63)-1))+(i&255)*672+304) == 1)
    hold_at = next(helper.BASE+128+(5*q(helper.BASE+16)+i)*64
        for i in range(q(helper.BASE+16)) if q(helper.BASE+128+(5*q(helper.BASE+16)+i)*64+8) == 1)
    controls = []
    for label, offset, value in (("rank5",node_at,5),("public_flag2",node_at+200,2),
                                 ("encoded_public_reference",node_at+200,(1<<32)|2),
                                 ("Hold_geometry_tag4",hold_at+32,4)):
        changed = bytearray(raw);struct.pack_into("<Q",changed,offset,value)
        try:
            helper.physical_domain(changed)
        except (ValueError,AssertionError) as error:
            controls.append(dict(name=label,status="REJECTED",reason=str(error),
                changed_offset=offset, changed_value=value,
                input_sha256=hashlib.sha256(changed).hexdigest()))
        else:
            raise AssertionError("copied physical mutation admitted: " + label)
    return baseline, controls


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("helper","source","canonical","fixture-root","output"):
        ap.add_argument("--"+key,type=Path,required=True)
    a = ap.parse_args()
    if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
        raise ValueError("unoptimized isolated -I -S -B required")
    spec = importlib.util.spec_from_file_location("original_resource_rank_guards",a.helper)
    helper = importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    fixture = {name:(a.fixture_root/name).read_bytes() for name in (
        "case_transport.py", "owner_view05.py", "owner_state.py", "source-obligations.json",
        "test_wrapped_scalar_resources.py")}
    relation, scope, controls = evaluate(helper,a.source.read_bytes(),a.canonical.read_bytes(),fixture)
    report = dict(status="PASS_SOURCE_ONLY",source_relation=relation,original_fixture=scope,
        negative_controls=controls,native_executed=False,numerical_or_resource_PASS_granted=False)
    with a.output.open("x") as f:
        f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],negative_controls=len(controls))))


if __name__ == "__main__":
    main()

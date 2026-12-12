#!/usr/bin/env python3
"""Source-only positive and semantic negative controls for original107 scope."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def evaluate(helper, source, canonical, recipe_raw):
    relation=helper.verify_source(source,canonical)
    recipe=helper.recipe_scope(recipe_raw)
    actual,historical=helper.functions(source),helper.functions(canonical)
    probes=[]
    rows=[
        ("selected_graph_is_old_mul","binary_saved_get",b'{"value":20}',b'{"value":3}'),
        ("slot0_expansion","binary_saved_get",b'{"value":2}',b'{"value":0}'),
        ("changed_delegated_slot","binary_saved_get",b"call(v18,v19,v20)",b"call(v18,v19,v19)"),
        ("changed_retained_old_body","softmin_output_previous_saved_get",b'{"value":7}',b'{"value":8}'),
        ("changed_caller","binary_saved_command",b'{"value":107}',b'{"value":108}'),
        ("changed_read_primitive","dptr",b"fn dptr(",b"fn incorrect_dptr("),
        ("changed_nested_owner_address","so_uget",b'{"value":139264}',b'{"value":0}'),
    ]
    for name,function,before,after in rows:
        changed=dict(actual)
        if before not in changed[function]:
            raise ValueError("real source mutation anchor absent")
        changed[function]=changed[function].replace(before,after,1)
        try:
            helper.source_relation(changed,historical)
        except (ValueError,AssertionError) as error:
            probes.append(dict(name=name,status="REJECTED",reason=str(error)))
        else:
            raise AssertionError("invalid source relation accepted: "+name)
    changed=dict(actual)
    changed["unexpected_saved_get_caller"]=actual["binary_saved_command"]
    try:
        helper.source_relation(changed,historical)
    except (ValueError,AssertionError) as error:
        probes.append(dict(name="unexpected_caller",status="REJECTED",reason=str(error)))
    else:
        raise AssertionError("unregistered actual getter caller accepted")
    return relation, recipe, probes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("helper","source","canonical","recipe","output"):
        ap.add_argument("--"+key,type=Path,required=True)
    a=ap.parse_args()
    if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
        raise ValueError("unoptimized isolated -I -S -B required")
    paths=[a.helper,a.source,a.canonical,a.recipe,Path(__file__)]
    originals={p.resolve(strict=True):p.read_bytes() for p in paths}
    spec=importlib.util.spec_from_file_location("original_saved_get_source_controls",a.helper)
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    source,canonical=originals[a.source.resolve()],originals[a.canonical.resolve()]
    relation,recipe,probes=evaluate(helper,source,canonical,originals[a.recipe.resolve()])
    for path,raw in originals.items():
        if path.read_bytes()!=raw:
            raise ValueError("bound source changed")
    report=dict(status="PASS_SOURCE_ONLY",source_relation=relation,original_recipe=recipe,
        negative_controls=probes,all_bound_inputs_unchanged=True,native_executed=False,
        numerical_or_resource_qualification_granted=False,
        inputs={str(p):dict(bytes=len(raw),sha256=sha(raw)) for p,raw in originals.items()})
    with a.output.open("x") as f:
        f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],negative_controls=len(probes),native_executed=False)))


if __name__=="__main__":
    main()


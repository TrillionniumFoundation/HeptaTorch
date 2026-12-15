#!/usr/bin/env python3
"""Derive actual narrow_copy collection, preserving complete original Torch custody."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

PARENT_SHA='d11551e95da3b16cb2b0bbb0ab28c4794634182e0ebd04f7e62804c9adc5af34'

def derive(original):
    assert hashlib.sha256(original).hexdigest()==PARENT_SHA
    before=original.decode();text=before;edits=[]
    def replace(a,b):
        nonlocal text
        assert text.count(a)==1 and a!=b,a
        text=text.replace(a,b,1);edits.append(dict(before=a,after=b))
    replace('"""Collect actual six-dtype Torch clone(preserve_format) with complete private custody."""',
            '"""Collect actual narrow_copy72 in both release orders with unchanged private Torch custody."""')
    replace('ROOT = HERE.parents[1]','ROOT = None')
    replace('logical_hex=logical.hex(), version=value._version, is_view=value._is_view())',
            'logical_hex=logical.hex(), version=value._version, is_view=value._is_view(),\n'
            '                requires_grad=value.requires_grad, is_leaf=value.is_leaf,\n'
            '                grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,\n'
            '                has_grad=value.grad is not None, device=str(value.device), layout=str(value.layout))')
    replace('def main():\n','def main():\n    global ROOT\n')
    replace('    p.add_argument("--output", required=True, type=Path)\n',
            '    p.add_argument("--output", required=True, type=Path)\n    p.add_argument("--repository",required=True,type=Path)\n')
    replace('    a = p.parse_args()\n','    a = p.parse_args()\n    ROOT=a.repository.resolve(strict=True)\n')
    replace('    fixtures = load(HERE / "cases.py", "float_compare_reference_cases")\n',
            '    fixtures = load(HERE / "cases.py", "narrow_copy_reference_cases")\n'
            '    actual_case = load(HERE / "reference_case.py", "narrow_copy_actual_reference_case")\n')
    replace('    rows = fixtures.cases()\n','    rows = fixtures.cases()\n    total_snapshots=total_fields=exceptions=0\n')
    replace('HERE / "cases.py", fixtures.BASE_PATH,','HERE / "cases.py", HERE / "reference_case.py",')
    # Preserve original top-level source layout for all unchanged custody helpers.
    for name in ['rankn_f64_binary_v1/reference_identity.py','rankn_float_copysign_v1/reference_environment.py','rankn_half_arithmetic_v1/private_inventory.py']:
        token='HERE.parent / "'+name+'"';replacement='ROOT / "tests/'+name+'"'
        count=text.count(token);assert count>0
        for _ in range(count):
            at=text.index(token);old=text[max(0,at-35):at+len(token)+1]
            # One exact contiguous context is enough for repeated identity-path uses.
            assert text.count(old)==1
            replace(old,old.replace(token,replacement))
    start=text.index('        def make(recipe):\n');end=text.index('        assert pin.loaded_members',start)
    old=text[start:end]
    new='''        observations = a.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for sample in rows:
                for order in fixtures.RELEASE_ORDERS:
                    item=actual_case.execute(torch,pin,fixtures,snapshot,sample,order)
                    stream.write((json.dumps(item,sort_keys=True,separators=(",", ":"))+"\\n").encode())
                    completed+=1;total_snapshots+=item["snapshots"];total_fields+=item["fields"]
                    exceptions+=int(item["status"]!="captured")
                    print(json.dumps(dict(stage="actual-torch-narrow-copy",lifecycles=completed,id=sample["id"],release_order=order,status=item["status"])),flush=True)
'''
    replace(old,new)
    replace('schema="heptatorch.rankn-clone-common.reference.v1", status="PASS_PINNED_TORCH_RANKN_CLONE_COMMON",',
            'schema="heptatorch.narrow-copy60002.reference.v1", status="CAPTURED_PINNED_TORCH_NARROW_COPY72",')
    replace('cases=completed, calls=completed, value_results=sum(v["numel"] for row in rows for v in row["expected"].values()),',
            'cases=len(rows), calls=completed, snapshots=total_snapshots, fields=total_fields, captured_exceptions=exceptions,')
    replace('wheel=wheel, package=package, coverage=fixtures.coverage(rows),',
            'wheel=wheel, package=package, coverage=dict(recipes=72,release_orders=list(fixtures.RELEASE_ORDERS),snapshot_fields=list(fixtures.FIELDS)),')
    replace('oracle="actual fixed official Torch CPU clone(memory_format=torch.preserve_format); Cartesian address snapshots only",',
            'oracle="actual fixed official Torch CPU narrow_copy; unmodified raw storage and Cartesian logical observations",')
    replace('("status", "cases", "calls", "value_results", "population_sha256")',
            '("status", "cases", "calls", "snapshots", "fields", "captured_exceptions", "population_sha256")')
    restored=text
    for e in reversed(edits):
        assert restored.count(e['after'])==1
        restored=restored.replace(e['after'],e['before'],1)
    assert restored==before
    ast.parse(text)
    return text.encode(),dict(schema='heptatorch.narrow-copy.reference-whole-derivation.v1',before=before,after=text,edits=edits,
        complete_original_inverse=True,original_custody_predicates_preserved=True,official_Torch_executed=False)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,proof=derive(a.parent.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'reference.py').write_bytes(raw);(a.output/'whole-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),edits=len(proof['edits']),full_inverse=True)))

if __name__=='__main__':main()

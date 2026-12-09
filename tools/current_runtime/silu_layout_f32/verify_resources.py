#!/usr/bin/env python3
"""Verify both complete resource-source inverses and every original need predicate."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def need(value,message):
    if not value:raise ValueError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"isolated source-only resource derivation")
    proof=json.loads((HERE/"resource-derivation.json").read_bytes())
    results=[]
    for row in proof["rows"]:
        original=(ROOT/row["original_path"]).read_bytes()
        actual=(HERE/row["name"]).read_bytes()
        need(sha(original)==row["original_sha256"] and sha(actual)==row["candidate_sha256"],
             "both complete physical resource source identities")
        expected=original
        for edit in row["edits"]:
            before,after=edit["before"].encode(),edit["after"].encode()
            need(expected.count(before)==edit["count"] and after not in expected,
                 "each exact forward resource adaptation")
            expected=expected.replace(before,after)
        need(expected==actual,"complete independent source reconstruction")
        inverse=actual
        for edit in reversed(row["edits"]):
            before,after=edit["before"].encode(),edit["after"].encode()
            need(inverse.count(after)==edit["count"],"each exact full-source inverse site")
            inverse=inverse.replace(after,before)
        need(inverse==original,"entire original resource source restored")
        def predicates(raw):
            result=[]
            for node in ast.walk(ast.parse(raw)):
                if isinstance(node,ast.Call) and node.args and (
                    isinstance(node.func,ast.Name) and node.func.id=="need" or
                    isinstance(node.func,ast.Attribute) and node.func.attr in ("need","assert_results")):
                    result.append(ast.dump(node.args[0] if
                        not isinstance(node.func,ast.Attribute) or node.func.attr!="assert_results" else
                        ast.Tuple(elts=node.args,ctx=ast.Load()),include_attributes=False))
            return result
        old_predicates,new_predicates=predicates(original),predicates(actual)
        need(old_predicates==new_predicates and old_predicates,"all original need and full Owner cleanup predicates unchanged")
        rejected=[]
        for edit in row["edits"]:
            damaged=actual.replace(edit["after"].encode(),edit["before"].encode(),1)
            need(damaged!=actual and sha(damaged)!=row["candidate_sha256"],
                 "omitting each declared source adaptation changes the entire bound file")
            rejected.append(edit["role"])
        results.append(dict(name=row["name"],source_sha256=sha(actual),original_sha256=sha(original),
             complete_original_byte_inverse=True,preserved_predicate_count=len(old_predicates),
             omitted_adaptation_controls=rejected))
    result=dict(schema="heptatorch.silu-layout-f32.resource-source-controls.v1",
        status="PASS_COMPLETE_RESOURCE_SOURCE_INVERSES_ONLY",rows=results,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(result,sort_keys=True),flush=True)


if __name__=="__main__":main()

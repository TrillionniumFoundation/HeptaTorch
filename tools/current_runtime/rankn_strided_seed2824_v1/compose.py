#!/usr/bin/env python3
"""Admit complete rank0..64 physical-stride Half/BFloat16 external gradient geometry."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="8471744ca445dc0f031986c80623ec244b1c4b0d7279362ba2d198d4cf9512ae"
PARENT_FUNCTIONS=2824
FUNCTIONS=2825
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(source, count):
    rows = list(FUNCTION.finditer(source))
    values = {row[1]: row[0] for row in rows}
    need(len(values) == len(rows) == len(re.findall(r"^fn ", source, re.M)) == count,
         "complete unique function population")
    return values


def rename(body, before, after):
    token = "fn " + before + "("
    need(body.startswith(token) and body.count(token) == 1, "exact function declaration")
    return body.replace(token, "fn " + after + "(", 1)


def graph(bodies):
    edges = {name: set(CALL.findall(body)) for name, body in bodies.items()}
    external = set().union(*edges.values()) - bodies.keys()
    visited, active = set(), set()
    def visit(name):
        need(name not in active, "native call cycle: " + name)
        if name in visited:
            return
        active.add(name)
        for target in sorted(edges[name] & bodies.keys()):
            visit(target)
        active.remove(name)
        visited.add(name)
    for name in sorted(bodies):
        visit(name)
    return external






def compose(parent):
    raw=Path(parent).read_bytes()
    need(pin(raw)['sha256']==PARENT_SHA256,'entire exact2824 parent')
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    name='typedseed2815_input_geometry'
    before='  a45:u64 = const() {"value":4}\n'
    after='  a45:u64 = const() {"value":64}\n'
    old=original[name]
    need(old.count(before)==1 and after not in old,'one exact old rank4 input bound')
    derived=old.replace(before,after)
    need(derived.replace(after,before)==old,'entire original physical-stride input predicate inverse')
    prior_name='typedinline2757_previous_gradient_valid'
    highrank=rename(original[prior_name],prior_name,name)
    high_before='  a46:bool = compare.gt(a4,a45)\n'
    high_after='  a46:bool = compare.le(a4,a45)\n'
    contiguous='  a121:u64 = call(s_ok1,node_ok1) {"function":"u1555_rankn_typed_view_vjp_base_contiguous"}\n'
    strided='  a121:u64 = const() {"value":1}\n'
    need(highrank.count(before)==highrank.count(high_before)==highrank.count(contiguous)==1,
         'entire existing extended geometry gradient predicate')
    expected=highrank.replace(before,after).replace(high_before,high_after).replace(contiguous,strided)
    need(derived==expected,'all extended-geometry, generation, Version and lifecycle predicates unchanged')
    alias='rankseed2824_previous_input_geometry'
    need(alias not in original,'new complete original input predicate alias')
    preserved=rename(old,name,alias)
    combined=FUNCTION.sub(lambda m:derived if m[1]==name else m[0],source)+preserved
    successor=functions(combined,FUNCTIONS)
    for n,v in original.items():need(successor[n]==(derived if n==name else v),'every other parent function byte identical')
    recovered=FUNCTION.sub(lambda m:'' if m[1]==alias else original[m[1]],combined)
    need(recovered==source,'entire parent source including all nonfunction bytes recovered')
    need(graph(successor)==graph(original),'acyclic native call graph and same external dependencies')
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','whole original SSA checker')
    spec=importlib.util.spec_from_file_location('rankseed2824_original_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for n,v in successor.items():checker.check_function(n,v.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw,'all original input bytes unchanged')
    report=dict(status='PASS_COMPLETE_RANKN_STRIDED_SEED2824_SOURCE_INVERSE',schema='heptatorch.rankn-strided-seed2825.source.v1',
      parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      complete_parent_source_inverse=True,changed_functions=[name],added_functions=[alias],unchanged_parent_functions=PARENT_FUNCTIONS-1,
      whole_function_derivation=dict(original=pin(old),derived=pin(derived),before=before,after=after,whole_original_inverse=True),
      existing_extended_geometry_basis=dict(name=prior_name,original=pin(original[prior_name]),complete_lifecycle_predicates_match=True),
      all_function_SSA_and_block_arities_checked=True,source_checker=pin(checker_raw),native_call_graph_acyclic=True,
      original_contiguous_first_admission_and_all_internal_gradient_output_validators_unchanged=True,
      all_numerical_kernels_unchanged=True,rank_domain=[0,64],native_executed=False,Torch_executed=False,
      runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return combined.encode(),report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, report = compose(args.parent.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(raw)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","functions","source")}))


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""Admit bounded contiguous typed leaves with every original ownership guard."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="972e4d17a63bf0b888d819afd1291e4170ce0a15d4292892a3883a7d8e4f823a"
PARENT_FUNCTIONS=2848
FUNCTIONS=2849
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






def replace_once(body, before, after):
    need(body.count(before) == 1 and before != after,
         'exact single whole transformation site')
    changed = body.replace(before, after, 1)
    need(changed.count(after) == 1 and changed.replace(after, before, 1) == body,
         'entire literal transformation inverse')
    return changed


def compose(parent):
    raw=Path(parent).read_bytes()
    need(pin(raw)==dict(bytes=9301375,sha256=PARENT_SHA256),"whole exact frozen2848 parent")
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    public="typedclone2711_leaf_valid"
    alias="typedleaf2848_previous_leaf_valid"
    before='  v12:u64 = const() {"value":256}\n'
    after='  v12:u64 = const() {"value":262144}\n'
    changed=replace_once(original[public],before,after)
    kernel_path=Path(__file__).with_name("kernels.hepta");kernel_raw=kernel_path.read_bytes()
    kernels=functions(kernel_raw.decode(),1)
    need(set(kernels)=={public} and kernels[public]==changed and FUNCTION.sub("",kernel_raw.decode())=="",
         "entire authored leaf body differs only at its final count limit")
    need(alias not in original,"one fresh complete preserved body alias")
    previous=rename(original[public],public,alias)
    combined=replace_once(source,original[public],changed)+previous
    successor=functions(combined,FUNCTIONS)
    need(FUNCTION.sub("",combined)==FUNCTION.sub("",source),"all original top-level nonfunction bytes unchanged")
    inverse=replace_once(combined[:-len(previous)],changed,rename(previous,alias,public))
    need(inverse.encode()==raw,"independent entire exact2848 source byte inverse")
    need(set(successor)==set(original)|{alias},"exact complete function population")
    for name in original.keys()-{public}:
        need(successor[name]==original[name],"complete unchanged function: "+name)
    need(graph(successor)==graph(original),"complete acyclic graph and no new external calls")
    arities={}
    for name,body in successor.items():
        signature=re.match(r"^fn [^(]+\(([^)]*)\)",body).group(1)
        arities[name]=0 if not signature else len(signature.split(","))
    checked_calls=0
    for body in (changed,previous):
        for args,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',body):
            if target in arities:
                need((0 if not args else len(args.split(",")))==arities[target],"every new internal call arity")
                checked_calls+=1
    checker_path=Path(__file__).with_name("basis-source-checker.py");checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)["sha256"]=="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7",
         "whole original SSA and block arity checker")
    spec=importlib.util.spec_from_file_location("typedleaf2849_complete_original_checker",checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,body in successor.items():checker.check_function(name,body.encode())
    need(Path(parent).read_bytes()==raw and kernel_path.read_bytes()==kernel_raw
         and checker_path.read_bytes()==checker_raw,"all complete source inputs unchanged")
    report=dict(status="PASS_COMPLETE_TYPED_LEAF_CAPACITY2848_SOURCE_INVERSE",
        schema="heptatorch.typed-leaf-capacity2849.source.v1",parent=pin(raw),source=pin(combined),
        parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,complete_parent_source_inverse=True,
        complete_top_level_non_function_bytes_unchanged=True,changed_functions=[public],added_functions=[alias],
        unchanged_parent_functions=PARENT_FUNCTIONS-1,complete_original_public_function_aliases=True,
        original_public_function=pin(original[public]),derived_public_function=pin(changed),
        only_public_body_change=dict(before=before,after=after,occurrences=1),
        original_leaf_structure_and_incoming_census_unchanged=True,
        original_bound_gradient_identity_and_shape_predicates_unchanged=True,
        original_contiguous_layout_predicate_unchanged=True,
        original_half_and_bfloat_dtype_headers_unchanged=True,
        all_allocators_indexing_math_gradient_Version_and_Owner_release_functions_unchanged=True,
        requested_contiguous_leaf_numel_max=262144,previous_contiguous_leaf_numel_max=256,
        requested_leaf_data_bytes_max=524288,
        kernels=pin(kernel_raw),source_checker=pin(checker_raw),
        all_function_SSA_and_block_arities_checked=True,new_internal_call_arities_checked=checked_calls,
        native_call_graph_acyclic=True,no_new_external_calls=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        numerical_qualification_granted_by_source=False,full_pytorch_rewrite_complete=False)
    return combined.encode(),report


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();raw,report=compose(args.parent.resolve())
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(raw)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key]for key in ("status","functions","source")},sort_keys=True))


if __name__=="__main__":main()

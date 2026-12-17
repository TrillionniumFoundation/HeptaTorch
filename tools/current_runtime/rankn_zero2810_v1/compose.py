#!/usr/bin/env python3
"""Extend the exact2810 single-zero-axis reduction across the rank-N geometry union."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="6a1c5ef34ed6717265e69d6f7826238bbfa2a7bf7fe78328dd9e20497360dfe4"
PARENT_FUNCTIONS=2810
FUNCTIONS=2812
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
    need(pin(raw)['sha256']==PARENT_SHA256,'entire exact2810 parent')
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    specs={
      'inlinezero2794_selected':[
        ('four:u64 = const() {"value":4}','four:u64 = const() {"value":64}',1)],
      'inlinezero2794_admit':[
        ('av64:u64 = const() {"value":4}','av64:u64 = const() {"value":64}',1),
        ('av70:u64 = const() {"value":4}','av70:u64 = const() {"value":64}',1)]}
    added={};replacement={};derivations={}
    for name,edits in specs.items():
        value=original[name]
        for before,after,count in edits:
            need(value.count(before)==count and after not in value,'exact rank-bound substitution')
            value=value.replace(before,after)
        inverse=value
        for before,after,count in reversed(edits):
            need(inverse.count(after)==count,'entire inverse substitution site')
            inverse=inverse.replace(after,before)
        need(inverse==original[name],'complete original public function inverse')
        alias='ranknzero2810_previous_'+name
        added[alias]=rename(original[name],name,alias);replacement[name]=value
        derivations[name]=dict(original=pin(original[name]),derived=pin(value),
          edits=[dict(before=a,after=b,count=c) for a,b,c in edits],whole_original_inverse=True)
    need(not set(added)&set(original),'fresh preserved original aliases')
    combined=FUNCTION.sub(lambda m:replacement.get(m[1],m[0]),source)+''.join(added.values())
    successor=functions(combined,FUNCTIONS)
    for name,value in original.items():need(successor[name]==replacement.get(name,value),'every unchanged parent function')
    recovered=FUNCTION.sub(lambda m:'' if m[1] in added else original[m[1]],combined)
    need(recovered==source,'entire parent inverse including nonfunction bytes')
    need(graph(successor)==graph(original),'acyclic native calls with unchanged external dependencies')
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','whole original SSA checker')
    spec=importlib.util.spec_from_file_location('ranknzero2810_original_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,value in successor.items():checker.check_function(name,value.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw,'all original source inputs unchanged')
    report=dict(status='PASS_COMPLETE_RANKN2810_SINGLE_ZERO_AXIS_SOURCE_INVERSE',schema='heptatorch.rankn-zero2812.source.v1',
      parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      complete_parent_source_inverse=True,changed_functions=list(replacement),added_functions=list(added),
      unchanged_parent_functions=PARENT_FUNCTIONS-2,whole_function_derivations=derivations,
      all_function_SSA_and_block_arities_checked=True,source_checker=pin(checker_raw),native_call_graph_acyclic=True,
      rank_range=[0,64],added_ranks=[5,64],dtypes=[5,6],
      population='one zero-stride varying axis extent>2, nonoverlapping remaining geometry, existing count cap262144',
      unchanged_numerical_accumulator=True,unchanged_shape_union_ownership=True,
      unchanged_view_span_seed_shape_public_storage_and_version_checks=True,
      native_executed=False,Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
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


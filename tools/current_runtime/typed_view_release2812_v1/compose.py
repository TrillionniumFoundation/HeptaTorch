#!/usr/bin/env python3
"""Release direct typed view Tensor rows before decrementing their parent edges."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="ca24e0ee362ec37ab412f43b083a913f45b4bb898a45271c41729b52795a6b39"
PARENT_FUNCTIONS=2812
FUNCTIONS=2813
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
    need(pin(raw)['sha256']==PARENT_SHA256,'entire exact2812 parent')
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    name='dtype_original_graph_node_release'
    before='block classify(classify_s:mutbuf,classify_node:u64)\n'
    after="""block classify(typed_view_s:mutbuf,typed_view_node:u64)
  typed_view_selected:u64 = call(typed_view_s,typed_view_node) {"function":"typedview2765_view_selected"}
  typed_view_one:u64 = const() {"value":1}
  typed_view_matches:bool = compare.eq(typed_view_selected,typed_view_one)
  branch typed_view_matches ordered(typed_view_s,typed_view_node) ordinary_depth(typed_view_s,typed_view_node)
block ordinary_depth(classify_s:mutbuf,classify_node:u64)
"""
    need(original[name].count(before)==1 and after not in original[name],'one exact release dispatch insertion')
    derived=original[name].replace(before,after)
    need(derived.replace(after,before)==original[name],'entire original release body inverse')
    alias='viewrelease2812_previous_graph_node_release'
    added={alias:rename(original[name],name,alias)}
    need(alias not in original,'new preserved complete original release alias')
    combined=FUNCTION.sub(lambda m:derived if m[1]==name else m[0],source)+added[alias]
    successor=functions(combined,FUNCTIONS)
    for n,v in original.items():need(successor[n]==(derived if n==name else v),'every other original function byte identical')
    recovered=FUNCTION.sub(lambda m:'' if m[1]==alias else original[m[1]],combined)
    need(recovered==source,'entire parent inverse including all nonfunction bytes')
    need(graph(successor)==graph(original),'acyclic native calls and unchanged external dependencies')
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','whole original SSA checker')
    spec=importlib.util.spec_from_file_location('viewrelease2812_original_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for n,v in successor.items():checker.check_function(n,v.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw,'whole original inputs unchanged')
    report=dict(status='PASS_COMPLETE_TYPED_VIEW_RELEASE2812_SOURCE_INVERSE',schema='heptatorch.typed-view-release2813.source.v1',
      parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      complete_parent_source_inverse=True,changed_functions=[name],added_functions=[alias],
      unchanged_parent_functions=PARENT_FUNCTIONS-1,
      whole_function_derivations={name:dict(original=pin(original[name]),derived=pin(derived),before=before,after=after,whole_original_inverse=True)},
      all_function_SSA_and_block_arities_checked=True,source_checker=pin(checker_raw),native_call_graph_acyclic=True,
      ordered_release='existing tb221_graph_node_release_ordered selected for live typed direct views',
      legacy_families_217_and_220_unchanged=True,all_other_node_release_dispatch_unchanged=True,
      unchanged_tensor_row_release_and_parent_edge_validators=True,unchanged_numerical_kernel=True,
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


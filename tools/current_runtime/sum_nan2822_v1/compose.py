#!/usr/bin/env python3
"""Match the scalar horizontal NaN operand order in the two AVX2 sum routes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="606aae8a045e2e081916cbdbbed7e78c42bf9beb4578a66d4bdffbd648a723d3"
PARENT_FUNCTIONS=2822
FUNCTIONS=2824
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
    need(pin(raw)['sha256']==PARENT_SHA256,'entire exact2822 parent')
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    edits={
        'inlineorder2803_vector':('call(read_lane_acc,v17) {"function":"inlineorder2803_add"}',
                                 'call(v17,read_lane_acc) {"function":"inlineorder2803_add"}'),
        'typedseed2815_vector':('call(va,lane_value) {"function":"inlineorder2803_add"}',
                                'call(lane_value,va) {"function":"inlineorder2803_add"}'),
    }
    changed={};added={};derivations={}
    for name,(before,after) in edits.items():
        old=original[name]
        need(old.count(before)==1 and after not in old,'one exact scalar horizontal addition per route')
        new=old.replace(before,after)
        need(new.replace(after,before)==old,'entire original vector function inverse')
        changed[name]=new
        alias='sumnan2822_previous_'+name
        need(alias not in original,'new whole original function alias')
        added[alias]=rename(old,name,alias)
        derivations[name]=dict(original=pin(old),derived=pin(new),before=before,after=after,
            whole_original_inverse=True,alias=alias)
    combined=FUNCTION.sub(lambda m:changed.get(m[1],m[0]),source)+''.join(added.values())
    successor=functions(combined,FUNCTIONS)
    need(pin(combined)['sha256']=='8471744ca445dc0f031986c80623ec244b1c4b0d7279362ba2d198d4cf9512ae',
         'exact previously built candidate source bytes')
    for n,v in original.items():need(successor[n]==changed.get(n,v),'every unrelated original body byte identical')
    recovered=FUNCTION.sub(lambda m:'' if m[1] in added else original[m[1]],combined)
    need(recovered==source,'entire parent inverse including all nonfunction bytes')
    need(graph(successor)==graph(original),'acyclic native calls and unchanged external dependencies')
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','whole original SSA checker')
    spec=importlib.util.spec_from_file_location('sumnan2822_original_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for n,v in successor.items():checker.check_function(n,v.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw,'whole original inputs unchanged')
    report=dict(status='PASS_COMPLETE_SUM_NAN2822_SOURCE_INVERSE',schema='heptatorch.sum-nan2824.source.v2',
      parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      complete_parent_source_inverse=True,changed_functions=list(changed),added_functions=list(added),
      unchanged_parent_functions=PARENT_FUNCTIONS-len(changed),whole_function_derivations=derivations,
      all_function_SSA_and_block_arities_checked=True,source_checker=pin(checker_raw),native_call_graph_acyclic=True,
      sole_semantic_edit='scalar horizontal reduction calls give the incoming lane the first NaN operand priority',
      unchanged_vector_pair_and_row_and_cascade_operations=True,
      unchanged_tensor_owner_lifecycle_and_gradient_admission=True,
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


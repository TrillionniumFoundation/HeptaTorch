#!/usr/bin/env python3
"""Match pinned x86 AVX2 reduction order in the exact2803 HIA runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="1f4b6091d11357827fc08a5d2d50da41eb735693830039b7aa46af4d3f7e6734"
PARENT_FUNCTIONS=2803
FUNCTIONS=2810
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




KERNEL_SHA256='9d9b623a188fb67f5210caa432fbeda232a78026a90905e16136dd2eb45e89d2'

def compose(parent):
    raw=Path(parent).read_bytes()
    need(pin(raw)["sha256"]==PARENT_SHA256,"entire exact2803 parent")
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    path=Path(__file__).with_name('kernels.hepta');kernel_raw=path.read_bytes()
    need(pin(kernel_raw)['sha256']==KERNEL_SHA256,'whole authored HIA reduction source')
    authored=functions(kernel_raw.decode(),7)
    public='inlinezero2794_sum_axis';alias='inlineorder2803_previous_sum_axis'
    need(public in authored,'exact replaced reduction entry')
    added={name:value for name,value in authored.items() if name!=public}
    added[alias]=rename(original[public],public,alias)
    need(not set(added)&set(original),'fresh native function namespace')
    replacement={public:authored[public]}
    combined=FUNCTION.sub(lambda m:replacement.get(m[1],m[0]),source)+''.join(added.values())
    successor=functions(combined,FUNCTIONS)
    for name,value in original.items():need(successor[name]==replacement.get(name,value),'every unchanged parent function')
    recovered=FUNCTION.sub(lambda m:'' if m[1] in added else original[m[1]],combined)
    need(recovered==source and rename(successor[alias],alias,public)==original[public],
         'entire parent inverse including nonfunction bytes and old accumulator')
    need(graph(successor)==graph(original),'acyclic native calls with unchanged external dependencies')
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','entire original SSA checker')
    spec=importlib.util.spec_from_file_location('inlineorder2803_original_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,value in successor.items():checker.check_function(name,value.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw and path.read_bytes()==kernel_raw,
         'all complete original source inputs unchanged')
    report=dict(status='PASS_COMPLETE_INLINE2803_REDUCTION_ORDER_SOURCE_INVERSE',schema='heptatorch.typed-inline-order2810.source.v1',
      parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      kernels=pin(kernel_raw),complete_parent_source_inverse=True,changed_functions=[public],added_functions=list(added),
      unchanged_parent_functions=PARENT_FUNCTIONS-1,all_function_SSA_and_block_arities_checked=True,
      source_checker=pin(checker_raw),native_call_graph_acyclic=True,new_rank_range=[0,4],new_dtypes=[5,6],
      population='existing one zero-stride varying axis of extent>2 with count<=262144',
      accumulation='F32 ILP4 and 4-level cascade, 16-element x86 AVX2 reduced vector loads; one final storage cast',
      fixed_reference_git='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',fixed_reference_cpu_capability='AVX2',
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


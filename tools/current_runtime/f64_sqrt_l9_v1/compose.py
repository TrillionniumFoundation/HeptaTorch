#!/usr/bin/env python3
"""Compose the exact shared2475 parent with an explicit Intel L9 F64 sqrt profile."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
_emit_spec=importlib.util.spec_from_file_location("heptatorch_f64_sqrt_l9_emitter",HERE/"emit.py")
emit=importlib.util.module_from_spec(_emit_spec)
_emit_spec.loader.exec_module(emit)
CHECKER_SHA="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"


def compose(parent):
    checker=HERE/"source-checker.py"
    if hashlib.sha256(checker.read_bytes()).hexdigest()!=CHECKER_SHA:
        raise ValueError("whole fixed source checker")
    spec=importlib.util.spec_from_file_location("f64_ad_inherited_source_checker",checker)
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    inputs={}
    def capture(path):
        path=Path(path).resolve(strict=True);raw=h.read(path)
        pin=dict(bytes=len(raw),sha256=h.sha(raw))
        h.need(inputs.setdefault(str(path),pin)==pin,"stable complete source input")
        return raw
    parent_raw=capture(parent)
    for path in sorted(HERE.rglob("*")):
        h.need(not path.is_symlink(),"ordinary frozen source")
        if path.is_file() and "__pycache__" not in path.parts:capture(path)
    source,kernels,proof=emit.generate(parent_raw)
    before,after,authored=h.functions(parent_raw),h.functions(source),h.functions(kernels)
    h.need(len(before)==2475 and len(after)==proof["functions"],"complete parent/successor populations")
    h.need(h.external(before)==h.external(after),"no new external dependency")
    for name,body in {"native_f64_sqrt":after["native_f64_sqrt"],**authored}.items():
        h.check_function(name,body)
        h.need(all(m[1].decode() in after for m in h.CALL.finditer(body)),"all callees bound")
        edges={}
        for block in re.split(rb"(?=^block )",body,flags=re.M)[1:]:
            lines=block.splitlines();head=re.fullmatch(rb"block (\w+)\(([^\n]*)\)",lines[0])
            h.need(head is not None,"whole block declaration")
            label=head[1];known={x.split(b":")[0] for x in head[2].split(b",") if x}
            edges[label]=set();ended=False
            for line in lines[1:]:
                if line==b"end":continue
                h.need(not ended,"no instructions after a terminator")
                if line.startswith(b"  ret("):
                    uses=re.findall(rb"\b[A-Za-z_]\w*\b",line.split(b"(",1)[1]);ended=True
                elif line.startswith(b"  jump "):
                    uses=[x for part in re.findall(rb"\(([^()]*)\)",line) for x in part.split(b",") if x];ended=True
                    edges[label].update(re.findall(rb"(\w+)\([^()]*\)",line))
                elif line.startswith(b"  branch "):
                    uses=[line.split()[1]]+[x for part in re.findall(rb"\(([^()]*)\)",line) for x in part.split(b",") if x];ended=True
                    edges[label].update(re.findall(rb"(\w+)\([^()]*\)",line))
                else:
                    m=re.fullmatch(rb"  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?",line)
                    h.need(m is not None,"whole instruction syntax")
                    uses=[x for x in m[4].split(b",") if x]
                h.need(all(x in known for x in uses),"every SSA use is block-local: "+name)
                if not ended:known.add(m[1])
            h.need(ended,"each block terminates")
        visited=set();pending=[re.search(rb"entry\((\w+)\)",body)[1]]
        while pending:
            label=pending.pop()
            if label not in visited:visited.add(label);pending.extend(edges[label])
        h.need(visited==set(edges),"all new blocks reachable: "+name)
    dependencies=set();pending=list(authored)
    while pending:
        name=pending.pop()
        for m in h.CALL.finditer(after[name]):
            callee=m[1].decode()
            if callee in after and callee not in dependencies:
                dependencies.add(callee);pending.append(callee)
    for path,pin in inputs.items():
        raw=h.read(path);h.need(pin==dict(bytes=len(raw),sha256=h.sha(raw)),"every complete source input unchanged")
    proof.update(inputs=inputs,complete_transitive_dependency_identities={
        name:dict(bytes=len(after[name]),sha256=h.sha(after[name])) for name in sorted(dependencies)},
        unchanged_external_dependencies=sorted(h.external(before)),new_external_dependencies=[],
        native_blocks_and_callees_validated=True,all_block_local_uses_bound=True,
        partition_units_not_inferred=True)
    return source,kernels,proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();source,kernels,proof=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source);(a.output/"kernels.hepta").write_bytes(kernels)
    (a.output/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:proof[k] for k in ("status","functions","source","complete_parent_inverse")}))


if __name__=="__main__":main()

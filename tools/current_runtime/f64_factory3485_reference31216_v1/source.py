#!/usr/bin/env python3
"""Explicit whole-source adaptation of the original seven-process installer."""
from pathlib import Path
import argparse, ast, hashlib, json, sys

HERE = Path(__file__).resolve().parent
ORIGINAL_BYTES = 8779
ORIGINAL_SHA256 = "257c8c0517b1c1565c365358e28da1de1ffe8f2c3d9dab02bf926eb6dd2b196f"
PYTHON = dict(bytes=13363368, sha256="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
CAPSULE = dict(bytes=2805836, sha256="543188469d2458929949235834046d1b497dcbce5e984fe0d2724c78aebb0b13")
REPLACEMENTS = (
 ('PYTHON=dict(bytes=8020928,sha256="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f")',
  'PYTHON=dict(bytes=13363368,sha256="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")'),
 ('PYTHON_XZ=dict(bytes=2117544,sha256="fe6f3a9e2d7692aaa69265a46417794c6eb5c1f5b61d6ae35e02a541b2b5b9f0")',
  'PYTHON_XZ=dict(bytes=2805836,sha256="543188469d2458929949235834046d1b497dcbce5e984fe0d2724c78aebb0b13")'),
 ('compressed=repo/"artifacts/current_runtime/typed_leaf_hole2894_v1/python3.12.xz"',
  'compressed=repo/"artifacts/current_runtime/f64_factory3485_reference31216_v1/python3.12.xz"'),
)

def need(ok, message):
    if not ok:
        raise ValueError("complete reference31216 installer adaptation: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def function_bytes(raw):
    lines=raw.decode().splitlines(keepends=True)
    return {node.name: "".join(lines[node.lineno-1:node.end_lineno]).encode()
            for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)}

def calls(raw):
    tree=ast.parse(raw)
    main=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="main")
    result=[ast.dump(node, include_attributes=False) for node in ast.walk(main)
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="run"]
    need(len(result)==7, "all seven original supervised installation calls")
    return result

def transform(original):
    need(type(original) is bytes and pin(original)==dict(bytes=ORIGINAL_BYTES,sha256=ORIGINAL_SHA256),
         "entire fixed original installer")
    text=original.decode()
    for old,new in REPLACEMENTS:
        need(text.count(old)==1 and new not in text, "one complete original replacement boundary")
        text=text.replace(old,new,1)
    candidate=text.encode()
    restored=text
    for old,new in reversed(REPLACEMENTS):
        need(restored.count(new)==1 and old not in restored, "one complete reverse boundary")
        restored=restored.replace(new,old,1)
    need(restored.encode()==original, "entire original source inverse")
    before,after=function_bytes(original),function_bytes(candidate)
    need(list(before)==list(after) and set(before)=={"need","pin","save","run","main"},
         "complete ordered original function population")
    need(all(before[n]==after[n] for n in before if n!="main"),
         "all original process execution, stream, terminal, hash and rejection helpers unchanged")
    need(calls(original)==calls(candidate), "all seven full original argv expressions and timeouts unchanged")
    tree_before,tree_after=ast.parse(original),ast.parse(restored)
    need(ast.dump(tree_before)==ast.dump(tree_after), "complete AST round trip")
    proof=dict(schema="heptatorch.reference31216.original-seven-installer-source.v1",
        status="PASS_COMPLETE_ORIGINAL_INSTALLER_INVERSE_ONLY",
        original=pin(original),candidate=pin(candidate),changes=[dict(original=a,derived=b) for a,b in REPLACEMENTS],
        replacements=3,unchanged_complete_functions=["need","pin","save","run"],
        original_seven_supervised_calls_unchanged=True,original_per_process_budgets_unchanged=True,
        original_wheel_and_dependency_predicates_unchanged=True,complete_inverse=True,
        actual_interpreter_required=PYTHON,exact_runtime_version_required=[3,12,16],
        actual_installation_executed=False,Torch_executed=False,native_HIA_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return candidate,proof

def inverse(candidate):
    original=(HERE/"basis-environment.py").read_bytes()
    expected,proof=transform(original)
    need(type(candidate) is bytes and candidate==expected, "complete declared derived source")
    text=candidate.decode()
    for old,new in reversed(REPLACEMENTS):
        need(text.count(new)==1, "whole reverse literal")
        text=text.replace(new,old,1)
    need(text.encode()==original, "whole original recovery")
    return original,proof

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated active source assertions")
    candidate,proof=transform((HERE/"basis-environment.py").read_bytes())
    inverse(candidate)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"environment.py").write_bytes(candidate)
    (a.output/"report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=proof["status"],candidate=proof["candidate"],actual_installation_executed=False)))
if __name__=="__main__":main()

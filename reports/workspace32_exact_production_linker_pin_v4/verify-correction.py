#!/usr/bin/env python3
"""Verify the exact single linker-SHA correction and complete actual source terminals."""
import argparse, ast, hashlib, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD="63ccc847f9e0ae61f2642922d8023e3e75b71ae5a37d66d7a994ee009947fc68"
GOOD="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PKG="tests/generator_workspace32_abi59_ci_v1"
def need(ok,message):
    if not ok: raise ValueError(message)
def sha(data): return hashlib.sha256(data).hexdigest()
def functions(data):
    return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(data).body
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated verifier")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    args=parser.parse_args()
    old=(HERE/"basis/support.py").read_bytes()
    new=(args.repository/PKG/"support.py").read_bytes()
    need(old.count(BAD.encode())==1 and old.replace(BAD.encode(),GOOD.encode())==new,"one exact fixed-SHA correction")
    need(new.replace(GOOD.encode(),BAD.encode())==old,"complete original support inverse")
    need(functions(old)==functions(new),"all function and class AST bodies unchanged")
    oi=(HERE/"basis/source-index.json").read_bytes()
    ni=(args.repository/PKG/"source-index.json").read_bytes()
    need(oi.count(sha(old).encode())==1 and oi.replace(sha(old).encode(),sha(new).encode())==ni,"complete source-index inverse")
    original=json.loads(oi); current=json.loads(ni)
    expected=json.loads(oi)
    expected["files"][PKG+"/support.py"]["sha256"]=sha(new)
    need(current==expected and current["file_count"]==27,"one indexed SHA only, original 27 inputs")
    for name,row in current["files"].items():
        path=args.repository/name; raw=path.read_bytes()
        need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"all complete indexed source bytes")
        need(path.stat().st_mode&0o777==row["mode"],"all original source modes")
    observed={}
    for stage in ("source-preflight","capsule-source-stage"):
        directory=HERE/("actual-"+stage)
        request=json.loads((directory/"request.json").read_bytes())
        terminal=json.loads((directory/"runner.json").read_bytes())
        need(terminal["argv"]==request["argv"] and terminal["exit_code"]==0 and terminal["pid"]>0 and terminal["started"],"actual request/terminal")
        need(not terminal["forced_cleanup"] and not terminal["terminated_process_groups"]
             and not terminal["cleanup_errors"] and not terminal["running_descendants_after_cleanup"],"complete normal terminal")
        for stream in ("stdout","stderr"):
            raw=(directory/("runner."+stream)).read_bytes()
            need(terminal[stream+"_EOF"] and terminal[stream+"_bytes"]==len(raw)
                 and terminal[stream+"_sha256"]==sha(raw),"complete actual process stream")
        observed[stage]={key:terminal[key] for key in ("pid","exit_code","stdout_bytes","stderr_bytes","stdout_EOF","stderr_EOF")}
    manifest=json.loads((HERE/"original-capsule-manifest.json").read_bytes())
    members=manifest["members"]
    row=members["native/toolchain/stack-linker-session"]
    need(row["sha256"]==GOOD and row["bytes"]==450560,"original entire capsule production linker")
    print(json.dumps(dict(status="PASS_EXACT_SINGLE_PIN_BYTE_AND_AST_INVERSES_WITH_ACTUAL_SOURCE_TERMINALS",
      unchanged_functions_and_classes=len(functions(old)),source_files=27,actual=observed,
      full_local_source_archive_recovered=False,new_native_executed=False,ABI59_qualified=False,
      original131_qualified=False),sort_keys=True))
    return 0
if __name__=="__main__": raise SystemExit(main())

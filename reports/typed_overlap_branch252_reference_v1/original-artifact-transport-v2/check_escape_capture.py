#!/usr/bin/env python3
"""Exact source inverse and real regular-file capture controls; no network or numerics."""
import ast,hashlib,importlib.util,json,os,pathlib,stat,sys
ROOT=pathlib.Path(__file__).resolve().parent
REPO=ROOT/"repository"
def need(v,m):
    if not v: raise AssertionError(m)
def pin(p):
    b=p.read_bytes()
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def save(p,o):
    with p.open("x") as f:json.dump(o,f,sort_keys=True,indent=2);f.write("\n")
def main():
    out=ROOT/"actual-file-capture-controls-v1";out.mkdir()
    data=json.loads((ROOT/"source-inverse.json").read_bytes())
    old=(ROOT/"basis/run.py").read_text();new=(REPO/"tools/ci/typed_overlap_branch252_transport_v1/run.py").read_text()
    need(pin(ROOT/"basis/run.py")=={k:data["basis"][k] for k in ("bytes","sha256")},"whole old source")
    need(pin(REPO/"tools/ci/typed_overlap_branch252_transport_v1/run.py")=={k:data["candidate"][k] for k in ("bytes","sha256")},"whole new source")
    restored=new
    for e in reversed(data["edits"]):
        need(restored.count(e["new"])==1,"one complete inverse location")
        restored=restored.replace(e["new"],e["old"])
    need(restored==old,"entire original source restored")
    forward=old
    for e in data["edits"]:
        need(forward.count(e["old"])==1,"one complete forward location")
        forward=forward.replace(e["old"],e["new"])
    need(forward==new,"independent entire forward recomposition")
    a=ast.parse(old);b=ast.parse(new)
    oldb={n.name:ast.get_source_segment(old,n) for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    newb={n.name:ast.get_source_segment(new,n) for n in b.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    need(set(oldb)==set(newb) and all(oldb[n]==newb[n] for n in oldb if n!="main"),"all ordinary processing/readers/controls byte-identical")
    calls=[n for n in ast.walk(b) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="process" and n.args and isinstance(n.args[0],ast.List)]
    flagged=[n for n in calls if any(isinstance(x,ast.Constant) and x.value=="--allow-escape-sequences" for x in n.args[0].elts)]
    need(len(flagged)==2,"only the two raw-file commands have the option")
    spec=importlib.util.spec_from_file_location("capture",REPO/"tools/ci/typed_overlap_branch252_transport_v1/run.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    payload=bytes(range(256))+b"exact-log\x1b[31mtext\x1b[0m\n"
    code="import sys;sys.stdout.buffer.write(bytes.fromhex("+repr(payload.hex())+"))"
    terminal=mod.process([sys.executable,"-I","-S","-B","-c",code],out/"file-output",10,file_limit=1024,address_limit=256<<20)
    need((out/"file-output/stdout").read_bytes()==payload and (out/"file-output/stderr").read_bytes()==b"","whole binary/escape bytes captured only in file")
    need(terminal["stdout"]==pin(out/"file-output/stdout") and terminal["exit_code"]==0,"complete actual positive file process")
    rejected=False
    try:
        mod.process([sys.executable,"-I","-S","-B","-c","import os;os.write(1,b'x'*64);os.write(1,b'y')"],out/"bounded-file-output",10,file_limit=64,address_limit=256<<20)
    except AssertionError:
        failure=json.loads((out/"bounded-file-output/terminal.json").read_bytes())
        need(failure["exit_code"]!=0 and failure["stdout"]["bytes"]<=64 and failure["timed_out"] is False,"original bounded output failure retained")
        rejected=True
    need(rejected,"file cap must reject output overflow")
    report={"status":"PASS_EXACT_TWO_OPTION_SOURCE_INVERSE_AND_ACTUAL_FILE_CAPTURE",
        "whole_source_inverse":True,"whole_source_forward":True,
        "all_other_function_bodies_byte_identical":sorted(n for n in oldb if n!="main"),
        "explicit_raw_file_commands":len(flagged),"actual_positive_file_captures":1,
        "actual_file_cap_refusals":1,"payload":pin(out/"file-output/stdout"),
        "original_reference_restarted":False,"Torch_HIA_native_executed":False,
        "actual_gh_network_request_executed_by_this_control":False}
    save(out/"report.json",report)
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()

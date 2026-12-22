"""Run the frozen complex32 qualification against explicit native products."""
import argparse,json,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import restore
def main():
    p=argparse.ArgumentParser();p.add_argument("--inputs-sha256",required=True);p.add_argument("--restored",type=Path,required=True);p.add_argument("--bindings",type=Path,required=True);p.add_argument("--products",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root,index,watch=restore.load_inputs(a.inputs_sha256);R=restore.direct(a.restored);watch.update(restore.snapshot(R,index["restored_files"]))
    rr=restore.parse(restore.read(R/"restore-report.json")[0]);restore.need(rr["inputs_sha256"]==a.inputs_sha256 and rr["status"]=="PASS_COMPLETE_OFFLINE_RESTORE","same whole restored bundle")
    original=restore.parse(restore.read(R/"candidate32-v1/input.json")[0]);products_raw,prod_pin=restore.read(a.products);watch[prod_pin["path"]]=prod_pin
    products=restore.parse(products_raw);restore.need(set(products)=={"image","runtime","manifest","build"},"four explicit native products")
    for name,pin in products.items():
        _,r=restore.read(pin["path"],pin);watch[r["path"]]=r
        if name!="build":restore.need({k:pin[k] for k in ("bytes","sha256")}=={k:original["products"][name][k] for k in ("bytes","sha256")},"fixed qualified native "+name)
    bindings=restore.direct(a.bindings)
    restore.need({p.name for p in bindings.iterdir() if p.suffix==".py"}==set(original["modules"]),"complete exact thirteen client modules")
    for name,pin in original["modules"].items():
        _,r=restore.read(bindings/name,pin);watch[r["path"]]=r
    out=restore.direct(a.output);restore.need(not out.exists() and out.parent.is_dir() and out!=R and R not in out.parents,"absent output outside restored inputs")
    inp=original
    inp["output"]=str(out/"native32");inp["products"]=products;inp["bindings"]=str(bindings)
    inp["fixture"]={**inp["fixture"],"path":str(R/"fixture/FIXTURE_INPUTS.json")}
    for key in ("checker","supervisor"):
        inp[key]={**inp[key],"path":str(R/"helpers"/("check.py" if key=="checker" else "process_supervisor.py"))}
    for name,pin in inp["original78_inputs"].items():pin["path"]=str(R/"original78"/name)
    inp["reference"]["case_results"]["path"]=str(R/"reference-v1/case-results.jsonl");inp["reference"]["report"]["path"]=str(R/"reference-v1/report.json")
    inp["source"]=restore.read(R/"fixture/controller.py")[0].decode()
    request=restore.js(inp);argv=[sys.executable,"-I","-S","-B",str(R/"fixture/controller.py")]
    out.mkdir(mode=0o700);(out/"controller-input.json").write_bytes(request)
    invocation={"argv":argv,"cwd":str(out),"env":{"PATH":"/usr/bin:/bin"},"stdin":{"bytes":len(request),"sha256":restore.sha(request)},"timeout":900}
    (out/"actual-process-request.json").write_bytes(restore.js(invocation))
    with (out/"stdout").open("xb") as stdout,(out/"stderr").open("xb") as stderr:
        proc=subprocess.run(argv,input=request,cwd=out,env=invocation["env"],stdout=stdout,stderr=stderr,timeout=900,check=False)
    (out/"terminal.json").write_bytes(restore.js({"exit_code":proc.returncode,"timed_out":False,"stdout":restore.read(out/"stdout")[1],"stderr":restore.read(out/"stderr")[1]}))
    restore.need(proc.returncode==0,"controller terminal success")
    raw,native_pin=restore.read(out/"native32/report.json");native=restore.parse(raw)
    restore.need(native["status"]=="PASS_BOUNDED_NATIVE_CONTRACTS" and native["all32_contracts_pass"] is True and native["lifetime_pass"] is True and native["saved_wire_full_bytes_equal"] is True,"all frozen native and reference contracts")
    restore.unchanged(watch);restore.snapshot(R,index["restored_files"])
    report={"schema":"heptatorch.complex-rankn32.run-report.r40.v1","status":"PASS_RESTORED_SOURCE_NATIVE32","cases":32,"owned":8,"negative_controls":24,"torch_reference_cases":native["bounded_torch_reference"]["cases"],
            "torch_compared_fields":native["bounded_torch_reference"]["compared_fields"],"native_report":native_pin,"native_frames":native["native_frames"],"native_commands":native["native_commands"],
            "lifetime_pass":True,"saved_wire_full_bytes_equal":True,"complete_input_bytes_and_nine_fields_unchanged":True,"compiler_executed":False,"torch_executed_this_run":False,"frozen_actual_torch_capture_used":True,
            "explicit_products":products,"inputs_sha256":a.inputs_sha256,"full_pytorch_rewrite_complete":False}
    raw=restore.js(report);(out/"report.json").write_bytes(raw)
    print(json.dumps({**report,"report":{"path":str(out/"report.json"),"bytes":len(raw),"sha256":restore.sha(raw)}},sort_keys=True))
if __name__=="__main__":main()

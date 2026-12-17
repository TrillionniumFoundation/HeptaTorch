#!/usr/bin/env python3
"""Two preserved normal protocol recipes on the fresh unified CLI executable."""
import sys
AUDIT={"Torch_import_attempts":0}
def audit(event,args):
    if event=="import" and args and str(args[0]).split(".")[0]=="torch":
        AUDIT["Torch_import_attempts"]+=1
        raise RuntimeError("protocol smoke imports no Torch")
sys.addaudithook(audit)
import hashlib,importlib.util,json,pathlib
ROOT=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1")
HERE=pathlib.Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,m):
    if not v:raise ValueError(m)
def module(name,path,sha):
    need(hashlib.sha256(path.read_bytes()).hexdigest()==sha,"whole source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated smoke process")
    output=ROOT/"protocol-smoke-v1";output.mkdir(exist_ok=False)
    binary=ROOT/"cold-first/native/heptatorch"
    need(hashlib.sha256(binary.read_bytes()).hexdigest()=="94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac","exact fresh built CLI executable")
    build=json.loads((ROOT/"cold-first/native/build.json").read_bytes())
    need(build["source_sha256"]=="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e" and build["native_sha256"]=="94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac","actual CLI source and image binding")
    driver=module("fixed_original100_smoke_basis",HERE/"basis-native100.py","4fd6c058daa6e3c1c8854c2912cf2d641756063143381657963e9c0ad737f8b3")
    wire=module("fixed_original_protocol",HERE/"protocol.py","7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")
    specs=[driver.recipe(5,5,"CV","empty"),driver.recipe(6,64,"CVCV","transpose")]
    results=[]
    for number,spec in enumerate(specs):
        result=driver.execute(binary,output,wire,number,spec)
        need(result["status"]=="PASS_ACTUAL_NATIVE_EXACT_INTEGER_CHAIN","complete original protocol case")
        results.append(result)
    rows=[]
    for p in sorted(output.glob("*/result.json")):
        j=json.loads(p.read_bytes())
        need(j["actual_exit_code"]==0 and j["error"] is None,"actual native EOF exit")
        rows.append({"path":str(p),**pin(p.read_bytes()),"actual_pid":j["actual_pid"],"frames":j["frames"],"owners":j["owner_snapshots"]})
    need(len(rows)==2 and AUDIT=={"Torch_import_attempts":0},"exact selected smoke population")
    report={"schema":"heptatorch.unified2806.actual-protocol-smoke.v1","status":"PASS_TWO_ORIGINAL_PROTOCOL_RECIPES_ON_FRESH_UNIFIED_CLI",
        "scope":"Exactly two original recipes; full original100 qualification is separate",
        "source_sha256":build["source_sha256"],"native_sha256":build["native_sha256"],
        "basis_source":pin((HERE/"basis-native100.py").read_bytes()),"cases":2,"results":results,"native_records":rows,
        "frames":sum(r["frames"] for r in rows),"complete_owner_endpoints":sum(r["owners"] for r in rows),
        "all_original_recipe_wire_owner_and_release_predicates_unchanged":True,"audit":AUDIT,
        "fresh_Torch_reference_executed":False,"full_PyTorch_qualified":False}
    (output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","cases","frames","complete_owner_endpoints","native_sha256","audit")}),flush=True)
if __name__=="__main__":main()

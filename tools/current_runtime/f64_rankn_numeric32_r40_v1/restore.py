"""Restore all60 files from published capacity and the original complete numeric controller."""
import argparse,ast,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
PREFIX="tools/current_runtime/source/"
CAPACITY="tools/current_runtime/f64_numeric_capacity_r40_v1"
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output);work=out.with_name(out.name+".work")
    c.need(not out.exists()and not work.exists()and out.parent.is_dir()and pkg not in out.parents and pkg not in work.parents,"absent outputs outside package")
    idx=c.index(pkg,a.inputs_sha256)
    for name,pin in idx["repository_inputs"].items():c.read(repo/c.relative(name),pin)
    c.unchanged();work.mkdir(mode=0o700);(work/"base").mkdir();python=[sys.executable,"-I","-S","-B"];phases=[]
    phases.append(c.phase(work,"restore-published-capacity",python+[repo/CAPACITY/"restore.py","--repository",repo,"--output",work/"base/candidate","--inputs-sha256",idx["capacity_inputs"]["sha256"]],300))
    basis=work/"base/candidate"
    for name,pin in idx["basis_outputs"].items():c.read(basis/c.relative(name),pin)
    c.need(len(idx["basis_outputs"])==60,"complete60-file capacity basis")
    builder=c.module(basis/"tools/current_runtime/build.py",idx["basis_outputs"]["tools/current_runtime/build.py"],"numeric32_fixed_builder")
    raw=c.read(basis/PREFIX/"runtime.hepta",idx["basis_outputs"][PREFIX+"runtime.hepta"])[0]
    parsed=builder.parse_source(raw);c.need(len(parsed["definitions"])==3941,"exact3941 basis")
    structural=c.parse(c.read(pkg/"STRUCTURE.json",idx["files"]["STRUCTURE.json"])[0]);aggregate=raw
    c.need(len(structural)==7,"complete seven structural functions")
    for name,row in structural.items():
        before=c.read(pkg/c.relative(row["before"]["path"]),row["before"])[0];after=c.read(pkg/c.relative(row["after"]["path"]),row["after"])[0]
        c.need(parsed["definitions"][name]==before and before.splitlines()[0]==after.splitlines()[0],"whole structural signature and predecessor")
        if name!="strided60015_gradient_valid":
            c.need(aggregate.count(before)==1,"one structural body");aggregate=aggregate.replace(before,after,1)
    c.need(c.sha(aggregate)=="618fa4ae6b1ed9698b52a8f84464baeaf3bd546053a3c6d8c9833b87672d1519","qualified six-function structural aggregate")
    sp=c.put(work/"structural/runtime.hepta",aggregate)
    original=c.parse(c.read(pkg/"numeric-request.json",idx["files"]["numeric-request.json"])[0]);query=json.loads(json.dumps(original));source=c.read(pkg/"numeric-source.py",idx["files"]["numeric-source.py"])[0]
    c.need(query["driver_source"].encode()==source,"original numeric controller unchanged")
    query["base"]=str(work/"base");query["output"]=str(work/"numeric")
    query["structure"]["path"]=sp["path"]
    seed=structural["strided60015_gradient_valid"]["after"];query["seed"]["path"]=str(pkg/c.relative(seed["path"]))
    for name,item in query["patches"].items():
        body=parsed["definitions"][name];c.need(body==item["old_text"].encode()and c.sha(body)==item["old"]["sha256"],"numeric predecessor")
        item["old"]["path"]=c.put(work/"original-functions"/(name+".hepta"),body)["path"]
    for name,item in query["helper_sources"].items():
        body=parsed["definitions"][item["original"]];c.need(body==item["old_text"].encode()and c.sha(body)==item["old"]["sha256"],"specialized helper predecessor")
        item["old"]["path"]=c.put(work/"helper-originals"/(item["original"]+".hepta"),body)["path"]
    rebound=json.loads(json.dumps(query));rebound["base"]=original["base"];rebound["output"]=original["output"];rebound["structure"]["path"]=original["structure"]["path"];rebound["seed"]["path"]=original["seed"]["path"]
    for name,item in rebound["patches"].items():item["old"]["path"]=original["patches"][name]["old"]["path"]
    for name,item in rebound["helper_sources"].items():item["old"]["path"]=original["helper_sources"][name]["old"]["path"]
    c.need(rebound==original,"only controller dependency and output paths rebound")
    qp=c.put(work/"numeric-request.json",c.encoded(query))
    phases.append(c.phase(work,"original-numeric-source-controller",python+[pkg/"invoke_json.py","--program",pkg/"numeric-source.py","--program-sha256",idx["files"]["numeric-source.py"]["sha256"],"--input",work/"numeric-request.json","--input-sha256",qp["sha256"]],300))
    nr=c.parse(c.read(work/"numeric/report.json")[0])
    c.need(nr["status"]=="PASS_SOURCE_ONLY"and nr["functions"]==3950 and nr["units"]==42 and nr["source_external_calls"]==32751 and nr["wholebody_inverse"]and not nr["errors"],"complete24-function/9-helper qualified source")
    fd=c.parse(c.read(pkg/"FRONTEND_DELTA.json",idx["files"]["FRONTEND_DELTA.json"])[0]);modules={};data={}
    for name,pin in fd["before_modules"].items():
        b=c.read(basis/"client/heptatorch"/name,pin)[0]
        if name=="_tensor.py":
            old=fd["before_method"].encode();new=fd["after_method"].encode();c.need(b.count(old)==1,"whole as_strided predecessor");original_module=b;b=b.replace(old,new,1);c.need(b.replace(new,old,1)==original_module,"complete frontend inverse")
        ast.parse(b);p=fd["after_modules"][name];c.need(len(b)==p["bytes"]and c.sha(b)==p["sha256"],"exact13 paired frontend")
        data["client/heptatorch/"+name]=b;modules[name]=p
    c.need(len(modules)==13,"all13 frontend modules");data["CLIENT_INPUTS.json"]=c.encoded(modules)
    for name,pin in idx["source_outputs"].items():
        if name.startswith("tools/"):data[name]=c.read(work/"numeric/candidate"/c.relative(name),pin)[0]
    c.need(len(data)==60 and set(data)==set(idx["source_outputs"]),"all60 reconstructed files")
    for name,b in data.items():
        p=idx["source_outputs"][name];c.need(len(b)==p["bytes"]and c.sha(b)==p["sha256"],"complete exact final output")
    m=c.parse(data[PREFIX+"manifest.json"])
    def bind(path,digest):
        b,_=c.read(path);c.need(c.sha(b)==digest,"source unit pin");return b
    runtime,units,summary=builder.check_sources(m,work/"numeric/candidate"/PREFIX,bind)
    calls=sum(sum(v.decode()in u["imports"]for v in builder.CALL.findall(b))for _,b,u in units)
    c.need(builder.LIMITS==idx["limits"]and len(units)==42 and summary["functions"]==3950 and calls==32751,"unchanged14 limits,42 units,3950 functions,32751calls")
    c.unchanged();out.mkdir(mode=0o700);outputs={n:c.put(out/c.relative(n),b)for n,b in sorted(data.items())}
    c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(data),"exact restored membership")
    for n,p in outputs.items():
        _,v=c.read(out/c.relative(n),p);c.need(v==p,"created output identity")
    c.unchanged();report={"schema":"heptatorch.f64-rankn-numeric32.restore.r40.v1","status":"PASS_EXACT_60_FILE_NUMERIC32_RECONSTRUCTION","files":60,"native_source_files":44,"client_modules":13,"build_helpers":2,"functions":3950,"units":42,"changed_whole_functions":24,"new_helpers":9,"source_external_calls":32751,"original_numeric_controller_unchanged":True,"only_controller_paths_rebound":True,"complete_runtime_inverse_to_capacity":True,"complete_frontend_inverse_to_capacity":True,"all_input_bytes_and_nine_physical_fields_unchanged":True,"limits":idx["limits"],"outputs":outputs,"phases":phases,"native_runtime_executed":False,"compiler_executed":False,"torch_executed":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"files":60,"calls":32751}).decode(),end="",flush=True)
if __name__=="__main__":main()

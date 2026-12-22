#!/usr/bin/env python3
"""Reconstruct the pinned 3941-function integration from its 3935-function basis."""
import sys
if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode) or sys.flags.optimize:
    raise SystemExit("python3 -I -S -B required; optimized mode refused before output")
import argparse, hashlib, heapq, importlib.util, json, os, re, stat
from pathlib import Path, PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def unique(pairs):
    out={}
    for key,value in pairs:
        need(key not in out,"duplicate JSON key");out[key]=value
    return out
def parse(raw): return json.loads(raw,object_pairs_hook=unique)
def encoded(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def absolute(path):
    p=Path(path)
    need(p.is_absolute() and ".." not in p.parts and not any(x.is_symlink() for x in (p,*p.parents)),"absolute non-symlink path")
    return p
def relative(root,name):
    p=PurePosixPath(name)
    need(name and not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"normalized resource path")
    return absolute(root.joinpath(*p.parts))
def physical(path):
    value=path.stat();need(stat.S_ISREG(value.st_mode) and value.st_nlink==1,"single regular file")
    return {k:str(getattr(value,k)) for k in FIELDS}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--basis",required=True);p.add_argument("--output",required=True);p.add_argument("--inputs-sha256",required=True)
    args=p.parse_args();home=absolute(Path(__file__).absolute().parent);basis=absolute(args.basis);output=absolute(args.output)
    need(not output.exists(),"output must be absent")
    need(re.fullmatch("[0-9a-f]{64}",args.inputs_sha256),"explicit input SHA256")
    inputs,outputs={},{}
    def read(path,expected=None):
        path=absolute(path);before=physical(path);raw=path.read_bytes()
        need(physical(path)==before,"input changed while reading")
        row={"bytes":len(raw),"sha256":sha(raw),"physical":before}
        if isinstance(expected,str): need(row["sha256"]==expected,"whole-file hash: "+str(path))
        elif expected is not None:
            for k in ("bytes","sha256","physical"):
                if k in expected: need(row[k]==expected[k],"input "+k+": "+str(path))
        need(str(path) not in inputs or inputs[str(path)]==row,"input changed between reads")
        inputs[str(path)]=row;return raw
    contract=parse(read(home/"INPUTS.json",args.inputs_sha256))
    need(contract["schema"]=="heptatorch.integration3941.portable-source-inputs.r40.v1","contract schema")
    material={n:read(relative(home,n),pin) for n,pin in contract["resources"].items()}
    need(material["apply.py"]==read(Path(__file__).absolute()),"entry self binding")
    spec=importlib.util.spec_from_file_location("fixed_integrated_builder",home/"fixed_build.py")
    fixed=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixed)
    need(fixed.LIMITS==contract["limits"],"all fourteen original limits")
    source=basis/"tools/current_runtime/source"
    mr=read(source/"manifest.json",contract["base"]["manifest"])
    need(mr==material["BASE_MANIFEST.json"],"complete original manifest")
    manifest=parse(mr);raw,old_units,old_summary=fixed.check_sources(manifest,source,read)
    need({"bytes":len(raw),"sha256":sha(raw)}==contract["base"]["runtime"],"complete original runtime")
    need(len(old_units)==40 and old_summary["functions"]==3935 and old_summary["blocks"]==40391 and old_summary["instructions"]==181236,"exact original population")
    old=fixed.parse_source(raw)["definitions"];delta=parse(material["SOURCE_DELTA.json"])
    need(delta["schema"]=="heptatorch.integration3941.whole-function-delta.r40.v1","delta schema")
    need(len(delta["functions"])==33 and len({x["name"] for x in delta["functions"]})==33,"selected population")
    target=dict(old);modified=added=0
    for row in delta["functions"]:
        n=row["name"];before=None if row["before"] is None else row["before"].encode();after=row["after"].encode()
        need(target.get(n)==before and after.startswith(("fn "+n+"(").encode()) and after.endswith(b"\nend\n"),"complete before/after body: "+n)
        if before is None: added+=1
        else: modified+=1
        target[n]=after
    need((modified,added)==(27,6),"exact whole-body changes")
    order=delta["target_order"]
    need(len(order)==len(set(order))==3941 and set(order)==set(target),"complete aggregate order")
    new_raw=delta["target_header"].encode()+b"".join(target[n] for n in order)
    need({"bytes":len(new_raw),"sha256":sha(new_raw)}==contract["target"]["runtime"],"exact target aggregate")
    parsed=fixed.parse_source(new_raw)
    need(parsed["definitions"]==target and parsed["functions"]==3941 and parsed["blocks"]==40463 and parsed["instructions"]==181816,"complete target population")
    unselected=set(old)-{r["name"] for r in delta["functions"] if r["before"] is not None}
    need(len(unselected)==3908 and all(old[n]==target[n] for n in unselected),"3908 unchanged whole functions")
    inverse=dict(target)
    for row in delta["functions"]:
        if row["before"] is None: del inverse[row["name"]]
        else: inverse[row["name"]]=row["before"].encode()
    restored=raw.split(b"\n",1)[0]+b"\n"+b"".join(inverse[n] for n in old)
    need(restored==raw and inverse==old,"complete aggregate inverse")
    layout=parse(material["UNIT_LAYOUT.json"])
    need(layout["schema"]=="heptatorch.integration3941.exact-unit-layout.r40.v1" and len(layout["units"])==41,"unit layout")
    tmr=material["TARGET_MANIFEST.json"]
    need({"bytes":len(tmr),"sha256":sha(tmr)}==contract["target"]["manifest"],"exact target manifest")
    tm=parse(tmr)
    need([x["name"] for x in layout["units"]]==[x["name"] for x in tm["units"]],"complete unit order")
    originals={e["name"]:(e,b,p) for e,b,p in old_units};headers={}
    for e,b,p in old_units:
        if e["name"] in fixed.SUPPORT:
            for n in p["exports"]:
                body=p["definitions"][n];m=fixed.HEADER.match(body)
                headers[n]=body[:m.start(5)]+b"external()"+body[m.end(5):m.end()]
    for n,body in target.items():
        m=fixed.HEADER.match(body);need(m is not None,"function header")
        headers[n]=body[:m.start(5)]+b"external()"+body[m.end(5):m.end()]
        entry=m[5][6:-1];block=re.search(rb"^block "+re.escape(entry)+rb"\(([^\n]*)\)$",body,re.M)
        need(block is not None and block[1]==m[2],"exact function entry names/types")
    unit_bytes={}
    for row,entry in zip(layout["units"],tm["units"]):
        n=row["name"];need(n==entry["name"],"unit name binding")
        if n in fixed.SUPPORT:
            need(row["fixed_support"] and n in originals,"fixed support");b=originals[n][1]
        else:
            need(not row["fixed_support"] and len(row["definitions"])==len(set(row["definitions"])) and len(row["imports"])==len(set(row["imports"])),"unit declarations")
            b=row["header"].encode()+b"exports("+",".join(row["definitions"]).encode()+b")\n"+b"".join(headers[x] for x in row["imports"])+b"".join(target[x] for x in row["definitions"])
        need(len(b)==row["bytes"] and sha(b)==entry["sha256"],"whole target unit")
        unit_bytes[n]=b
    client=parse(material["CLIENT_INPUTS.json"])
    need(len(client)==13 and client==contract["client_modules"],"thirteen fixed client modules")
    for n,pin in client.items():
        b=material["client/heptatorch/"+n];need({"bytes":len(b),"sha256":sha(b)}==pin,"whole client module")
    for path,pin in list(inputs.items()): read(path,pin)
    output.mkdir(mode=0o700);os.umask(0o077)
    def put(name,b):
        p=relative(output,name);p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb") as stream:
            need(stream.write(b)==len(b),"full write");stream.flush();os.fsync(stream.fileno())
        p.chmod(0o600);need(p.read_bytes()==b,"full output readback")
        outputs[str(p)]={"bytes":len(b),"sha256":sha(b),"physical":physical(p)}
        return p
    for e,b,p in old_units: put("inverse/source/"+e["path"],b)
    put("inverse/source/runtime.hepta",raw);put("inverse/source/manifest.json",mr)
    put("candidate/tools/current_runtime/build.py",material["fixed_build.py"])
    put("candidate/tools/stack_budget/inspect_stack.py",material["inspect_stack.py"])
    put("candidate/tools/current_runtime/source/runtime.hepta",new_raw)
    put("candidate/tools/current_runtime/source/manifest.json",tmr)
    for entry in tm["units"]: put("candidate/tools/current_runtime/source/"+entry["path"],unit_bytes[entry["name"]])
    for n in client: put("candidate/client/heptatorch/"+n,material["client/heptatorch/"+n])
    put("CLIENT_INPUTS.json",material["CLIENT_INPUTS.json"])
    rebuilt,checked,summary=fixed.check_sources(tm,output/"candidate/tools/current_runtime/source",read)
    need(rebuilt==new_raw and summary["functions"]==3941 and len(checked)==41,"fixed parser and module DAG")
    exports={n:(e["name"],n) for e,b,p in checked for n in p["exports"]}
    graph={};external=0
    for e,b,p in checked:
        un=e["name"]
        for n,body in p["definitions"].items():
            graph[un,n]={(un,t.decode()) if t.decode() in p["definitions"] else exports[t.decode()] for t in fixed.CALL.findall(body)}
            external+=sum(t.decode() not in p["definitions"] for t in fixed.CALL.findall(body))
        if un in fixed.SUPPORT: need(b==originals[un][1],"support whole bytes unchanged")
        if un in originals:
            op=originals[un][2];called={t.decode() for body in op["definitions"].values() for t in fixed.CALL.findall(body)}
            need(set(op["imports"])-called <= set(p["imports"]),"original unused imports retained")
    pending={n:len(targets) for n,targets in graph.items()};callers={n:set() for n in graph}
    for n,targets in graph.items():
        for t in targets:
            need(t in graph,"unresolved scoped function");callers[t].add(n)
    ready=[n for n,k in pending.items() if not k];heapq.heapify(ready);resolved=[]
    while ready:
        n=heapq.heappop(ready);resolved.append(n)
        for p in sorted(callers[n]):
            pending[p]-=1
            if pending[p]==0: heapq.heappush(ready,p)
    need(len(graph)==len(resolved)==3969 and sum(map(len,graph.values()))==21375,"complete scoped function DAG")
    need(external==contract["target"]["source_external_calls"]==32768,"exact support-inclusive external calls")
    for e,b,p in old_units: need(read(output/"inverse/source"/e["path"])==b,"all forty original units inverse")
    need(read(output/"inverse/source/runtime.hepta")==raw and read(output/"inverse/source/manifest.json")==mr,"complete original source snapshot inverse")
    for path,pin in list(inputs.items()): read(path,pin)
    for path,pin in outputs.items():
        p=Path(path);b=p.read_bytes()
        need(physical(p)==pin["physical"] and len(b)==pin["bytes"] and sha(b)==pin["sha256"],"complete output bytes and nine fields")
    report={"schema":"heptatorch.integration3941.portable-source-replay.r40.v1","status":"PASS_COMPLETE_PORTABLE_SOURCE_AND_INVERSE","base":old_summary,"target":summary,"replaced_whole_functions":modified,"added_whole_functions":added,"unselected_whole_functions_unchanged":3908,"all_41_target_units_match_cold_source_bytes":True,"all_40_basis_units_and_runtime_manifest_exact_inverse":True,"fixed_support_whole_bytes_unchanged":True,"module_dag_acyclic":True,"scoped_function_dag_nodes":3969,"scoped_function_dag_edges":21375,"scoped_function_dag_acyclic":True,"source_external_calls":external,"source_headroom":0,"limits":fixed.LIMITS,"client_modules":client,"native_compilation_executed":False,"numerical_qualification_executed":False,"source_only":True,"all17_full_rewrite_gates":"HOLD","defaults_changed":False,"historical_physical_identity_not_claimed_for_copies":True,"inputs":inputs,"outputs":dict(outputs),"all_input_and_output_bytes_and_nine_fields_unchanged":True}
    p=put("report.json",encoded(report));b=p.read_bytes()
    print(json.dumps({"status":report["status"],"report":{"path":str(p),"bytes":len(b),"sha256":sha(b)},"runtime":contract["target"]["runtime"],"manifest":contract["target"]["manifest"],"source_external_calls":external},sort_keys=True))
if __name__=="__main__":
    main()

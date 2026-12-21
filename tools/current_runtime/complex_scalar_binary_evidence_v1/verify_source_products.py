#!/usr/bin/env python3
"""Recheck the frozen source inverse, 31 native products and original build limits."""
import argparse,hashlib,json,os,stat,struct,time,types
from pathlib import Path
ORIGINAL="/var/tmp/HeptaTorch-numeric-complex-binary-v1"
SOURCE="35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88"
IMAGE="2150572e4ce3d3daeb1cba162a2156373e93edba5e12889580b35672d4c056bc"
BASIS="e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016"
MANIFEST="6bdda3fa035b2e2d981461c0fc9667ee8a0e556c66c6ccb6eae7d4022364e8a8"
BUILD="9f902614dbd2b67cdbf3ecac090bfe649ed8c229564260fe7c85f87e7606ebbb"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,
        "blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,
        "link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,
        "stack_bytes":8388608,"stack_reserve_bytes":4096}
def require(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(s):
    return {"dev":str(s.st_dev),"ino":str(s.st_ino),"mode":s.st_mode,"nlink":s.st_nlink,
            "bytes":s.st_size,"mtime_ns":str(s.st_mtime_ns),"ctime_ns":str(s.st_ctime_ns)}
def main():
    ap=argparse.ArgumentParser(description=__doc__);g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--originals",action="store_true");g.add_argument("--restored",type=Path)
    ap.add_argument("--output",type=Path,required=True);args=ap.parse_args();started=time.monotonic()
    args.output.mkdir(parents=True,exist_ok=False)
    K=Path(ORIGINAL)if args.originals else args.restored/"originals/numeric_complex"
    C=K/"candidate-v9";S=C/"tools/current_runtime/source";B=K/"basis-v1/candidate/tools/current_runtime/source"
    N=K/"cold-candidate-v9-v1/native"
    P=K/"source-publication-v1/published-repository/tools/current_runtime/complex_scalar_binary_source_v1"
    observations={}
    def read(p,pin=None):
        fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
        with os.fdopen(fd,"rb")as f:
            before=physical(os.fstat(f.fileno()))
            require(stat.S_ISREG(before["mode"])and before["nlink"]==1,"regular input required: "+str(p))
            raw=f.read();after=physical(os.fstat(f.fileno()))
        require(before==after==physical(p.lstat()),"input changed: "+str(p))
        record={"bytes":len(raw),"sha256":sha(raw),"physical":before}
        require(p not in observations or observations[p]==record,"input rebound")
        observations[p]=record
        if pin is not None:require(record["sha256"]==pin,"input digest: "+str(p))
        return raw
    def obj(p,pin=None):return json.loads(read(p,pin))
    def emit(p,value):
        with p.open("x",encoding="utf8")as f:
            json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
    def module(name,path,pin):
        raw=read(path,pin);m=types.ModuleType(name);m.__file__=str(path)
        exec(compile(raw,str(path),"exec"),m.__dict__);return m
    builder=module("unchanged_build_reader",C/"tools/current_runtime/build.py",BUILDER)
    inspector=module("unchanged_stack_reader",C/"tools/stack_budget/inspect_stack.py",INSPECTOR)
    require(builder.LIMITS==LIMITS,"original 14 limits changed")
    manifest_raw=read(S/"manifest.json",MANIFEST);manifest=json.loads(manifest_raw)
    runtime,units,summary=builder.check_sources(manifest,S,lambda p,pin=None:read(p,pin))
    require(sha(runtime)==SOURCE and len(runtime)==12021645 and summary["functions"]==3770
            and len(units)==31 and summary["complete_core_bodies_matched"]==3770,"candidate source identity")
    basis=read(B/"runtime.hepta",BASIS);request=obj(C/"source-request.json","c579437af85d7ec912cb6ecc56568583c4b31392094e886de1825cd228c17b13")
    changes=request["changes"];helpers=request["helpers"];moves=request["complete_body_moves"]
    require(len(changes)==20 and len(helpers)==5 and len(moves)==2,"source delta counts")
    added=b"".join(r["body"].encode()for r in helpers)
    require(runtime.endswith(added),"whole helper suffix")
    inverse=runtime[:-len(added)]
    for r in reversed(changes):
        after=r["after"].encode();before=r["before"].encode()
        require(inverse.count(after)==1,"whole changed function occurrence: "+r["name"])
        require(read(P/"delta/after"/(r["name"]+".hepta"))==after,"published after body")
        require(read(P/"delta/before"/(r["name"]+".hepta"))==before,"published before body")
        inverse=inverse.replace(after,before)
    require(inverse==basis,"complete runtime inverse")
    for r in helpers:require(read(P/"delta/added"/(r["name"]+".hepta"))==r["body"].encode(),"published helper")
    current={};provider={};unit_by_name={}
    for entry,raw,parsed in units:
        unit_by_name[entry["name"]]=(entry,raw,parsed)
        if entry["name"]not in builder.SUPPORT:
            for name,body in parsed["definitions"].items():
                require(name not in current,"duplicate current core definition")
                current[name]=body;provider[name]=entry["name"]
    corrected=dict(current)
    for r in helpers:
        require(corrected.pop(r["name"])==r["body"].encode()and provider[r["name"]]==r["unit"],"helper placement")
    for r in changes:
        require(corrected[r["name"]]==r["after"].encode(),"changed body mismatch")
        corrected[r["name"]]=r["before"].encode()
    old_manifest=obj(B/"manifest.json","3846566e1010962dc74951e2160e25e8e646232a6d19f0e4ac87b42f8e31a4cd")
    inverse_units=[];old_provider={};old_core={}
    for entry in old_manifest["units"]:
        name=entry["name"];old=read(B/entry["path"],entry["sha256"])
        old_parsed=builder.parse_source(old,unit=True)
        if name in builder.SUPPORT:
            reconstructed=unit_by_name[name][1]
        else:
            first=next(m.start()for m in builder.HEADER.finditer(old)if m[5]!=b"external()")
            reconstructed=old[:first]+b"".join(corrected[n]for n in old_parsed["definitions"])
            for n,b in old_parsed["definitions"].items():
                require(n not in old_core,"duplicate old core definition")
                old_core[n]=b;old_provider[n]=name
        require(reconstructed==old,"complete unit body/prefix/order inverse: "+name)
        inverse_units.append({"name":name,"bytes":len(old),"sha256":sha(old),"complete_inverse":True})
    require(corrected==old_core,"all old function bodies recovered")
    moved={r["name"]:r for r in moves}
    for name,old_unit in old_provider.items():
        if name in moved:
            r=moved[name]
            require(old_unit==r["from"]and provider[name]==r["to"]and current[name]==old_core[name],"whole unchanged move")
        else:require(provider[name]==old_unit,"unlisted whole function move: "+name)
    external_calls=sum(sum(t.decode()in parsed["imports"]for t in builder.CALL.findall(raw))
                       for entry,raw,parsed in units)
    require(external_calls==32722 and external_calls<=32768,"original external-call capacity")
    build=obj(N/"build.json",BUILD)
    require(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["limits"]==LIMITS
            and not build["objects_reused"]and build["all_inputs_unchanged"],"cold build status or limits")
    for flag in("runtime_qualified","full_pytorch_rewrite_complete","historical_runtime_executed",
                "result_executable_executed","torch_executed"):
        require(build[flag]is False,"build-only scope flag: "+flag)
    require(read(N/"runtime.hepta")==runtime and read(N/"manifest.json")==manifest_raw,"producer source copies")
    require(len(build["units"])==31 and len(build["processes"])==32,"full cold tool cardinality")
    objects=[];views=[];tool_rows=[]
    for i,(entry,raw,parsed)in enumerate(units):
        name=entry["name"];u=build["units"][i];p=build["processes"][i]
        require(u["name"]==p["name"]==name,"tool order")
        require(read(N/(name+".hepta"))==raw,"compiler source bytes: "+name)
        data=read(N/(name+".o"),u["object_sha256"]);stderr=read(N/(name+".stderr"))
        require(len(data)==u["object_bytes"]<=LIMITS["object_bytes"]and len(data)>=64
                and data[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",data,16)[0]==1
                and struct.unpack_from("<H",data,18)[0]==62,"relocatable object envelope: "+name)
        require(u["source_sha256"]==sha(raw)and u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0,
                "object build record")
        require(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]
                and p["input_sha256"]==sha(raw)and p["input_bytes"]==len(raw)
                and p["stdout_sha256"]==sha(data)and p["stdout_bytes"]==len(data)
                and not stderr and p["stderr_bytes"]==0 and p["stderr_sha256"]==sha(stderr),"complete compiler receipts")
        views.append(inspector.inspect(raw,data));objects.append(data)
        tool_rows.append({"name":name,"source_bytes":len(raw),"object_bytes":len(data),
                          "object_sha256":sha(data),"complete_stdout_stderr_verified":True})
    budget=inspector.longest(views);stack={k:v for k,v in budget.items()if k!="per_function_path_bytes"}
    require(stack==build["stack"]and stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]
            and stack["required_stack_bytes"]<=LIMITS["stack_bytes"]
            and stack["reserved_helper_and_startup_bytes"]==LIMITS["stack_reserve_bytes"],"recomputed stack budget")
    request_bytes=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"
    request_bytes+=b"".join(struct.pack("<Q",len(o))+o for o in objects)
    require(request_bytes==read(N/"link.request.bin")and len(request_bytes)<=LIMITS["link_bytes"],"complete linker request")
    image=read(N/"heptatorch",IMAGE);link=build["processes"][-1];stderr=read(N/"link.stderr")
    require(len(image)==13946880==build["native_bytes"]and len(image)<=LIMITS["image_bytes"]
            and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2
            and struct.unpack_from("<H",image,18)[0]==62 and stat.S_IMODE((N/"heptatorch").stat().st_mode)==0o500,"native ELF")
    require(link["name"]=="link"and link["started"]and link["exit_code"]==0 and link["stdout_EOF"]
            and link["stderr_EOF"]and link["input_bytes"]==len(request_bytes)
            and link["input_sha256"]==sha(request_bytes)and link["stdout_bytes"]==len(image)
            and link["stdout_sha256"]==IMAGE and not stderr and link["stderr_bytes"]==0
            and link["stderr_sha256"]==sha(stderr),"complete linker receipt")
    tool_rows.append({"name":"link","input_bytes":len(request_bytes),"image_bytes":len(image),
                      "image_sha256":IMAGE,"complete_stdout_stderr_verified":True})
    before=obj(K/"cold-candidate-v9-v1/inputs-before.json")
    after=obj(K/"cold-candidate-v9-v1/inputs-after.json")
    require(before==after and len(before)==37 and len(build["inputs"])==37,"complete 37-input custody")
    require({r["path"]for r in before}==set(build["inputs"]),"producer input membership")
    for row in before:
        require(row["path"].startswith(ORIGINAL+"/"),"unexpected external build input")
        p=K/row["path"][len(ORIGINAL)+1:];raw=read(p,row["sha256"])
        require(len(raw)==row["bytes"]and build["inputs"][row["path"]]=={"bytes":len(raw),"sha256":sha(raw)},"producer input bytes")
        current_physical=observations[p]["physical"]
        require(stat.S_IMODE(current_physical["mode"])==row["mode"],"restored input mode")
        if args.originals:
            require(all(current_physical[k]==row[k]for k in("dev","ino","nlink","bytes","mtime_ns","ctime_ns")),"original input physical identity")
    for name,pin in(("stack-module-compiler",builder.COMPILER),("stack-linker-session",builder.LINKER)):
        require(read(N/"toolchain"/name,pin)==read(K/"basis-v1/toolchain"/name,pin),"complete tool snapshot")
        require(stat.S_IMODE((N/"toolchain"/name).stat().st_mode)==0o500,"tool snapshot mode")
    failures=[]
    for version in(5,6,8):
        F=K/("cold-candidate-v"+str(version)+"-v1/native");b=obj(F/"build.json")
        require(b["status"]=="FAIL"and not(F/"heptatorch").exists(),"historical cold failure must remain")
        rows=[]
        for p in b["processes"]:
            name=p["name"];require(name!="link","unexpected historical linker stage")
            source=read(F/(name+".hepta"));stdout=read(F/(name+".o"));stderr=read(F/(name+".stderr"))
            require(p["input_bytes"]==len(source)and p["input_sha256"]==sha(source),"failed attempt source")
            require(p["stdout_bytes"]==len(stdout)and p["stdout_sha256"]==sha(stdout)
                    and p["stderr_bytes"]==len(stderr)and p["stderr_sha256"]==sha(stderr)
                    and p["stdout_EOF"]and p["stderr_EOF"],"failed attempt complete streams")
            rows.append({"name":name,"exit_code":p["exit_code"],"stdout_bytes":len(stdout),"stderr_bytes":len(stderr)})
        require(rows and rows[-1]["exit_code"]!=0,"historical refusal lost")
        failures.append({"version":version,"build_status":b["status"],"tools":rows,"image_present":False})
    regression_raw=read(K/"regressions-v9-v1/report.json")
    require(regression_raw==read(P/"evidence/regressions322.json"),"322 source-package receipt")
    regression=json.loads(regression_raw)
    require(regression["status"]=="PASS"and regression["total"]==regression["passed"]==322
            and regression["all_inputs_physically_unchanged"],"frozen regression322 receipt")
    nested_raw=read(K/"nested24-v9-v1/actual/report.json")
    require(nested_raw==read(P/"evidence/nested24-report.json"),"nested source-package receipt")
    nested=json.loads(nested_raw)
    require(nested["status"]=="PASS"and nested["cases"]==nested["passed"]==24
            and nested["sessions"]==24 and nested["frames"]==1626 and not nested["failures"],"frozen nested24 receipt")
    root_paths={
        "root_forward32":"/var/tmp/HeptaTorch-complex-binary-frontend-root-v2",
        "root_reverse32":"/var/tmp/HeptaTorch-complex-reverse32-root-v1",
        "root_legacy_binary":"/var/tmp/HeptaTorch-complex-legacy-binary-root-v1",
    }
    def root_path(label):
        return Path(root_paths[label])if args.originals else args.restored/"originals"/label
    positive=[]
    for label,evidence in(("root_forward32","root-forward32-report.json"),("root_reverse32","root-reverse32-report.json")):
        raw=read(root_path(label)/"actual-native-v1/report.json")
        require(raw==read(P/"evidence"/evidence),"positive source-package receipt")
        r=json.loads(raw)
        require(r["status"]=="PASS"and r["cases"]==r["passed"]==32 and r["sessions"]==32
                and r["frames"]==1560 and r["comparisons"]==1152 and not r["failures"]
                and r["image"]=={"bytes":13946880,"sha256":IMAGE},"frozen positive32 receipt")
        positive.append({"root":label,"cases":32,"frames":1560,"comparisons":1152})
    legacy=obj(root_path("root_legacy_binary")/"actual-v1/report.json")
    assessment=obj(root_path("root_legacy_binary")/"successor-assessment.json")
    ids=sorted(op+"_bad_other_complex"for op in("add","sub","mul","div"))
    require(legacy["status"]=="FAIL"and legacy["passed_cases"]==32 and legacy["passed_controls"]==8
            and sorted(r["id"]for r in legacy["failures"])==ids,"legacy four rejections must remain failed")
    require(assessment["legacy_child_exit_code"]==1 and assessment["legacy_report_status"]=="FAIL"
            and assessment["raw_legacy_report_unmodified"]and assessment["real_cases_passed"]==32
            and assessment["noncomplex_controls_passed"]==8 and assessment["old_complex_rejection_rows"]==ids,
            "explicit successor assessment")
    require(all(physical(p.lstat())==r["physical"]for p,r in observations.items()),"reader input changed")
    emit(args.output/"checked-inputs.json",{str(p):r for p,r in sorted(observations.items(),key=lambda x:str(x[0]))})
    report={"status":"PASS_COMPLETE_SOURCE_INVERSE_AND_NATIVE_PRODUCTS","elapsed_seconds":time.monotonic()-started,
            "source_sha256":SOURCE,"manifest_sha256":MANIFEST,"image_sha256":IMAGE,"image_bytes":len(image),
            "functions":3770,"modified_bodies":20,"added_helpers":5,"whole_unchanged_moves":moves,
            "complete_runtime_inverse":True,"whole_unit_inverses":inverse_units,
            "unit_inverse_method":"Reverse complete current bodies and recover frozen old prefixes/order; original reader validates candidate imports, signatures and partition.",
            "units":31,"cold_tools":tool_rows,"external_calls":external_calls,"external_call_limit":32768,
            "limits":LIMITS,"stack":stack,"link_request_bytes":len(request_bytes),
            "historical_failed_colds":failures,"historical_build_inputs":37,
            "original_physical_input_comparison":bool(args.originals),"reader_inputs":len(observations),
            "all_reader_inputs_physically_unchanged":True,"frozen_regressions322":"PASS","frozen_nested24":"PASS",
            "frozen_positive_cases":positive,"legacy_four_complex_rejections_preserved":"FAIL",
            "legacy_32_real_and_8_noncomplex_controls":"PASS",
            "native_executed":False,"compiler_executed":False,"Torch_executed":False,
            "default_promoted":False,"source33_qualified":False,"original35_qualified":False,
            "global_ownership_qualified":False,"full_rewrite_complete":False}
    emit(args.output/"report.json",report)
    print(json.dumps({k:report[k]for k in("status","elapsed_seconds","units","external_calls","reader_inputs","complete_runtime_inverse")},sort_keys=True))
if __name__=="__main__":raise SystemExit(main())

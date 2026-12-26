#!/usr/bin/env python3
"""Assemble six fixed packages with scalar protocols, requires-grad state and uint8 transport."""
import argparse,hashlib,json,os,stat,subprocess,sys,types
from pathlib import Path

def need(value,message):
    if not value: raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encode(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()

def read(path):
    path=Path(path)
    need(not any(p.is_symlink() for p in (path,*path.parents)),"symlink input")
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb") as stream:
        before=os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input")
        raw=stream.read()
        after=os.fstat(stream.fileno())
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(before)==fields(after),"input changed during read")
    return raw

def write(path,raw):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())

def relative(name):
    p=Path(name)
    need(name and not p.is_absolute() and ".." not in p.parts and "\\" not in name
         and p.as_posix()==name,"unsafe relative path")
    return p

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--all64-package",type=Path)
    parser.add_argument("--mean-package",type=Path)
    parser.add_argument("--marker-package",type=Path)
    parser.add_argument("--bridge-package",type=Path)
    parser.add_argument("--complex-package",type=Path)
    parser.add_argument("--scalar-package",type=Path)
    parser.add_argument("--compiler",type=Path)
    parser.add_argument("--linker",type=Path)
    args=parser.parse_args()
    need(sys.version_info>=(3,12) and not sys.flags.optimize,"CPython 3.12+ with assertions")
    need(bool(args.compiler)==bool(args.linker),"supply compiler and linker together")
    root=Path(__file__).absolute().parent
    out=args.output.absolute()
    need(not any(p.is_symlink() for p in (out,*out.parents)) and not out.exists(),
         "fresh output without symlink components required")
    lock=json.loads(read(root/"LOCK.json"))
    mr=read(root/"PACKAGE_MANIFEST.json")
    need(pin(mr)==lock["manifest"],"entry manifest")
    members=json.loads(mr)["files"]
    need({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
         ==set(members)|{"LOCK.json","PACKAGE_MANIFEST.json"},"entry membership")
    package={}
    for name,identity in members.items():
        raw=read(root/relative(name))
        need(pin(raw)==identity,"entry member "+name)
        package[name]=raw
    inputs=json.loads(package["INPUTS.json"])
    expected=json.loads(package["FINAL96.json"])
    manifest_raw=package["manifest.json"]
    deps={}
    for name,argument in (("all64",args.all64_package),("mean",args.mean_package),("marker",args.marker_package),("bridge",args.bridge_package),("complex",args.complex_package),("scalar",args.scalar_package)):
        spec=inputs["dependencies"][name]
        path=argument.absolute() if argument else root.parent/spec["directory"]
        need(not out.is_relative_to(path) and not path.is_relative_to(out),"separate output and packages")
        saved={}
        for member,identity in spec["files"].items():
            raw=read(path/relative(member))
            need(pin(raw)==identity,"dependency identity "+name+"/"+member)
            saved[member]=raw
        deps[name]=(path,spec,saved)
    out.mkdir(parents=True)
    report={"schema":"heptatorch.portable-current96-assembly.v1","status":"ASSEMBLING",
            "source_files":82,"client_files":14,"unit_count":64,
            "objects_reused":False,"compiler_executed":False,"linker_executed":False,
            "native_executed":False,"torch_executed":False,
            "source_admission_executed":False,"full_pytorch_rewrite_complete":False,
            "stages":[]}
    def save():
        temporary=out/"REPORT.json.tmp"
        temporary.write_bytes(encode(report))
        temporary.replace(out/"REPORT.json")
    def run_stage(name,argv,timeout):
        row={"name":name,"argv":list(map(str,argv)),"timeout_seconds":timeout,
             "started":True,"stdout_EOF":False,"stderr_EOF":False}
        report["stages"].append(row)
        save()
        try:
            result=subprocess.run(list(map(str,argv)),cwd=out,env={},
                                  stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
            stdout,stderr=result.stdout,result.stderr
            row.update(exit_code=result.returncode,stdout_EOF=True,stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b"",error.stderr or b""
            row.update(timed_out=True)
            write(out/"logs"/(name+".stdout"),stdout)
            write(out/"logs"/(name+".stderr"),stderr)
            row.update(stdout=pin(stdout),stderr=pin(stderr))
            save()
            raise
        write(out/"logs"/(name+".stdout"),stdout)
        write(out/"logs"/(name+".stderr"),stderr)
        row.update(stdout=pin(stdout),stderr=pin(stderr))
        save()
        need(result.returncode==0 and not stderr,"stage failed: "+name)
    try:
        for name,(path,spec,saved) in deps.items():
            if name in ("complex","scalar"): continue  # Each runs once below with its exact preceding 82+14 input.
            destination=out/"replay"/name
            run_stage(name,[sys.executable,"-I","-B","-S",path/"replay_local_static.py",
                            "--output",destination],spec["timeout_seconds"])
            result=json.loads(read(destination/"REPORT.json"))
            need(result["status"]==spec["expected_status"],"replay status "+name)
            report["stages"][-1]["report"]=pin(read(destination/"REPORT.json"))
        base=out/"replay"/"all64"
        source={p.relative_to(base/"static-source82").as_posix():read(p)
                for p in (base/"static-source82").rglob("*") if p.is_file()}
        old_client={p.relative_to(base/"static-client14").as_posix():read(p)
                    for p in (base/"static-client14").rglob("*") if p.is_file()}
        need(set(source)==set(expected["source82"]) and set(old_client)==set(expected["client14"]),
             "complete base 82+14 membership")
        before_source=dict(source)
        source_dir=out/"source82"
        module=types.ModuleType("original_current_runtime_builder")
        module.__file__=str(source_dir/"tools/current_runtime/build.py")
        exec(compile(source["tools/current_runtime/build.py"],module.__file__,"exec"),module.__dict__)
        need(module.LIMITS==expected["original14_limits"],"original fourteen limits")
        mean=deps["mean"][0]
        old_owner=read(mean/"source/owner.deadparams.hepta")
        new_owner=read(mean/"source/owner.mean-v2.deadparams.hepta")
        owner_name="tools/current_runtime/source/units/scan3920v1_27.hepta"
        need(source[owner_name]==old_owner,"all64 owner is the exact Mean parent")
        a=module.parse_source(old_owner,unit=True)
        z=module.parse_source(new_owner,unit=True)
        changed=sorted(n for n in a["definitions"] if a["definitions"][n]!=z["definitions"].get(n))
        need(changed==["f32_multiaxis_reduce_nograd_r46_v1","native_f32_owned_graph_query_r46_v1"],
             "exact two changed HIA functions")
        for field in ("functions","signatures","imports","exports"):
            need(a[field]==z[field],"owner ABI "+field)
        runtime_name="tools/current_runtime/source/runtime.hepta"
        runtime=source[runtime_name]
        inverse=[]
        for name in changed:
            old,new=a["definitions"][name],z["definitions"][name]
            need(runtime.count(old)==1,"single whole runtime definition "+name)
            runtime=runtime.replace(old,new,1)
            inverse.append((name,old,new))
        restored=runtime
        for name,old,new in reversed(inverse):
            need(restored.count(new)==1,"single whole reverse definition "+name)
            restored=restored.replace(new,old,1)
        need(restored==source[runtime_name],"whole runtime forward/reverse")
        source[runtime_name]=runtime
        source[owner_name]=new_owner
        marker_path=deps["marker"][0]
        source["tools/current_runtime/source/manifest.json"]=read(marker_path/"source/manifest.before.json")
        client={name:read(mean/"client14"/relative(name)) for name in expected["client14"]}
        marker_module=types.ModuleType("current96_mean_marker")
        marker_module.__file__=str(marker_path/"marker.py")
        exec(compile(deps["marker"][2]["marker.py"],marker_module.__file__,"exec"),marker_module.__dict__)
        source,client,marker_report=marker_module.apply_to_source(source,client,marker_path)
        bridge_path=deps["bridge"][0]
        bridge_module=types.ModuleType("current96_finalizer_bridge")
        bridge_module.__file__=str(bridge_path/"APPLY_CLIENT_BRIDGE.py")
        exec(compile(deps["bridge"][2]["APPLY_CLIENT_BRIDGE.py"],bridge_module.__file__,"exec"),bridge_module.__dict__)
        client,bridge_report=bridge_module.apply_client14(client,bridge_path)
        write(out/"FINALIZER_BRIDGE_APPLICATION.json",encode(bridge_report))
        report["finalizer_client_bridge_application"]=pin(read(out/"FINALIZER_BRIDGE_APPLICATION.json"))
        need(pin(source["tools/current_runtime/source/manifest.json"])==inputs["bridge8"]["source82"]["tools/current_runtime/source/manifest.json"],"complete bridge8 manifest")
        write(out/"MARKER_APPLICATION.json",encode(marker_report))
        report["mean_omitted_marker_application"]=pin(read(out/"MARKER_APPLICATION.json"))
        need({name for name in source if source[name]!=before_source[name]}
             =={runtime_name,owner_name,"tools/current_runtime/source/units/scan3920v1_02.hepta",
                "tools/current_runtime/source/manifest.json"},
             "only runtime, owner27, marker owner02 and manifest change")
        need({n:pin(b) for n,b in source.items()}==inputs["bridge8"]["source82"] and
             {n:pin(b) for n,b in client.items()}==inputs["bridge8"]["client14"],"whole bridge8 input before new ordered stages")
        base_directory=out/"base-bridge8"
        for dirname,tree in (("source82",source),("client14",client)):
            for name,raw in sorted(tree.items()): write(base_directory/dirname/relative(name),raw)
        write(base_directory/"ASSEMBLED_FILES.json",encode(inputs["bridge8"]))
        complex_path,complex_spec,_=deps["complex"]
        complex_output=out/"replay"/"complex"
        run_stage("complex",[sys.executable,"-I","-B","-S",complex_path/"replay_local_static.py",
                            "--base-assembly",base_directory,"--output",complex_output],
                  complex_spec["timeout_seconds"])
        complex_report=json.loads(read(complex_output/"REPORT.json"))
        need(complex_report["status"]==complex_spec["expected_status"],"complete complex state/truth static replay")
        report["stages"][-1]["report"]=pin(read(complex_output/"REPORT.json"))
        source={p.relative_to(complex_output/"source82").as_posix():read(p)
                for p in (complex_output/"source82").rglob("*") if p.is_file()}
        client={p.relative_to(complex_output/"client14").as_posix():read(p)
                for p in (complex_output/"client14").rglob("*") if p.is_file()}
        report["complex_state_and_truth_application"]=pin(read(complex_output/"APPLICATION.json"))
        need({n:pin(b) for n,b in source.items()}==inputs["source11"]["source82"] and
             {n:pin(b) for n,b in client.items()}==inputs["source11"]["client14"],
             "complete frozen SOURCE11 before sixth stage")
        scalar_base=out/"base-source11"
        for dirname,tree in (("source82",source),("client14",client)):
            for name,raw in sorted(tree.items()): write(scalar_base/dirname/relative(name),raw)
        write(scalar_base/"ASSEMBLED_FILES.json",encode(inputs["source11"]))
        scalar_path,scalar_spec,_=deps["scalar"]
        scalar_output=out/"replay"/"scalar"
        run_stage("scalar",[sys.executable,"-I","-B","-S",scalar_path/"replay_local_static.py",
                            "--base-assembly",scalar_base,"--complex-package",complex_path,
                            "--output",scalar_output],scalar_spec["timeout_seconds"])
        scalar_report=json.loads(read(scalar_output/"REPORT.json"))
        need(scalar_report["status"]==scalar_spec["expected_status"],"complete sixth static replay")
        report["stages"][-1]["report"]=pin(read(scalar_output/"REPORT.json"))
        source={p.relative_to(scalar_output/"source82").as_posix():read(p)
                for p in (scalar_output/"source82").rglob("*") if p.is_file()}
        client={p.relative_to(scalar_output/"client14").as_posix():read(p)
                for p in (scalar_output/"client14").rglob("*") if p.is_file()}
        report["scalar_requires_uint8_application"]=pin(read(scalar_output/"APPLICATION.json"))
        need(source["tools/current_runtime/source/manifest.json"]==manifest_raw,"final complete scalar/requires/uint8 manifest")
        for tree,expected_tree in ((source,expected["source82"]),(client,expected["client14"])):
            for name,raw in tree.items():
                need(pin(raw)==expected_tree[name],"final whole-file identity "+name)
        virtual_root=Path("/fixed-current-source")
        prefix="tools/current_runtime/source/"
        def bind(path,sha=None):
            name=path.relative_to(virtual_root).as_posix()
            raw=source[prefix+name]
            if sha is not None: need(pin(raw)["sha256"]==sha,"manifest member")
            return raw
        _,units,summary=module.check_sources(json.loads(manifest_raw),virtual_root,bind)
        need(summary==expected["summary"],"whole runtime typed/owner/ABI/DAG summary")
        external={entry["name"]:sum(target.decode() in parsed["imports"]
                                  for body in parsed["definitions"].values()
                                  for target in module.CALL.findall(body))
                  for entry,raw,parsed in units}
        need(external==expected["per_unit_external_calls"] and sum(external.values())==24245,
             "all external calls")
        for dirname,tree in (("source82",source),("client14",client)):
            for name,raw in sorted(tree.items()):
                write(out/dirname/relative(name),raw)
        write(out/"ASSEMBLED_FILES.json",encode({"source82":{n:pin(b) for n,b in source.items()},
                                                "client14":{n:pin(b) for n,b in client.items()}}))
        report.update(status="PASS_CURRENT96_SOURCE_ASSEMBLY",functions=summary["functions"],
                      blocks=summary["blocks"],instructions=summary["instructions"],
                      external_calls=sum(external.values()),whole_runtime_forward_reverse=True,
                      all96_expected_bytes_equal=True,typed64_owners_ABI_DAG_checked=True,
                      original14_limits=module.LIMITS,
                      source_changes=sorted(n for n in source if source[n]!=before_source[n]),
                      client_changes=sorted(n for n in client if client[n]!=old_client[n]))
        save()
        if args.compiler:
            compiler,linker=args.compiler.absolute(),args.linker.absolute()
            for path,key in ((compiler,"compiler"),(linker,"linker")):
                need(pin(read(path))==inputs["toolchain"][key],"pinned "+key)
            run_stage("cold64",[sys.executable,"-I","-B","-S",source_dir/"tools/current_runtime/build.py",
                               "--manifest",source_dir/"tools/current_runtime/source/manifest.json",
                               "--source-root",source_dir/"tools/current_runtime/source",
                               "--compiler",compiler,"--linker",linker,"--output",out/"cold"],600)
            build=json.loads(read(out/"cold/build.json"))
            need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"]
                 and not build["objects_reused"] and len(build["processes"])==65,
                 "original complete65 cold build")
            need(build["limits"]==expected["original14_limits"],"cold original limits")
            for process in build["processes"]:
                need(process["started"] and process["exit_code"]==0
                     and process["stdout_EOF"] and process["stderr_EOF"]
                     and process["stderr_bytes"]==0,"each actual complete compiler/linker result")
            need(pin(read(out/"cold/heptatorch"))==inputs["expected_native"],"exact expected linked image")
            report.update(status="PASS_CURRENT96_SOURCE_ASSEMBLY_AND_COLD64",
                          compiler_executed=True,linker_executed=True,actual_new_processes=65,
                          native=inputs["expected_native"],build_report=pin(read(out/"cold/build.json")))
        for name,(path,spec,saved) in deps.items():
            for member,raw in saved.items():
                need(read(path/member)==raw,"dependency changed "+name+"/"+member)
        for name,raw in package.items():
            need(read(root/name)==raw,"entry changed "+name)
        for dirname,tree in (("source82",source),("client14",client)):
            need({p.relative_to(out/dirname).as_posix() for p in (out/dirname).rglob("*") if p.is_file()}
                 ==set(tree),"output membership")
            for name,raw in tree.items():
                need(read(out/dirname/name)==raw,"output changed")
        report["all_inputs_and_outputs_unchanged"]=True
        save()
        print(json.dumps({k:report[k] for k in ("status","source_files","client_files","functions",
                          "external_calls","compiler_executed","linker_executed","native_executed",
                          "source_admission_executed","full_pytorch_rewrite_complete")},sort_keys=True),flush=True)
        return 0
    except Exception as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        save()
        raise

if __name__=="__main__":
    raise SystemExit(main())

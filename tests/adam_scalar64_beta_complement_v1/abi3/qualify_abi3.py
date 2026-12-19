#!/usr/bin/env python3
"""Run the frozen 290 beta-complement cases with the exact ABI3 HIA tools."""
import argparse, hashlib, json, resource, stat, struct, subprocess, sys, time, traceback, types
from pathlib import Path
PINS = {
"stack-module-compiler": (729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
"stack-linker-session": (450560,"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),
"complement.hepta": (16397,"56ca8ac5f92400941903804959d843b197fa368a1a535d4d9dca1f9b709e2402"),
"abi3_wire.hepta": (2759,"82eb23c5c3f22ca761b446191ddc90d125bc3b9961170fa381adfa5444019cbb"),
"portable_input32.py": (18771,"ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"),
"inspect_stack.py": (4962,"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
"workload": (41083,"1a4e384cf1d1704eb4ca7ce19da89c4ae0473b45c8f0d0ea3d3b2622577393c7")}
def need(ok,message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(raw): return dict(bytes=len(raw),sha256=sha(raw))
def js(value): return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def unique(pairs):
    result={}
    for k,v in pairs:
        need(k not in result,"duplicate JSON key: "+k)
        result[k]=v
    return result
def read(path):
    a=path.stat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input required")
    raw=path.read_bytes(); b=path.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns),
         "input changed while reading")
    return raw
def limits():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_STACK,(32768,32768))
    resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--toolchain",type=Path,required=True)
    p.add_argument("--workload",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    here=Path(__file__).resolve().parent; out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.adam-beta-complement.native-abi3.v1",status="CHECKING_INPUTS",
        processes=[],generations=[],cases=[],expected_values_derived_from_hia=False,
        installed_hia_service_evaluated=False,optimizer_wire_integrated=False,
        optimizer_power64_implemented=False,full_pytorch_rewrite_complete=False,torch_imported=False)
    bound={}
    def save():
        temp=out/"report.json.tmp"; temp.write_bytes(js(report)); temp.replace(out/"report.json")
    def bind(path,key=None):
        path=path.resolve(strict=True); raw=read(path)
        if key is not None: need((len(raw),sha(raw))==PINS[key],"whole input identity: "+key)
        need(path not in bound or bound[path]==raw,"bound input changed"); bound[path]=raw
        return raw
    def module(name,raw,path):
        m=types.ModuleType(name); m.__file__=str(path)
        exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
        return m
    def run(tool,payload,directory,label,native=False):
        directory.mkdir(parents=True,exist_ok=True)
        (directory/(label+".stdin")).write_bytes(payload)
        rec=dict(name=label,executable=str(tool),executable_sha256=sha(read(tool)),input=pin(payload),
                 started=False,stdout_EOF=False,stderr_EOF=False,timeout_seconds=30 if native else 120,
                 empty_PATH=True,output_directory=str(directory.relative_to(out)))
        if native: rec["limits"]=dict(core=0,stack=32768,address_space=256<<20,CPU_seconds=10)
        report["processes"].append(rec); save(); started=time.monotonic(); rec["started"]=True
        try:
            proc=subprocess.run([str(tool)],input=payload,capture_output=True,cwd=directory,
                env={"PATH":""},timeout=30 if native else 120,preexec_fn=limits if native else None)
            stdout,stderr=proc.stdout,proc.stderr
            rec.update(exit_code=proc.returncode,stdout_EOF=True,stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b"",error.stderr or b""
            (directory/(label+".stdout")).write_bytes(stdout); (directory/(label+".stderr")).write_bytes(stderr)
            rec.update(timed_out=True,stdout=pin(stdout),stderr=pin(stderr),elapsed_seconds=time.monotonic()-started)
            save(); raise
        (directory/(label+".stdout")).write_bytes(stdout); (directory/(label+".stderr")).write_bytes(stderr)
        rec.update(stdout=pin(stdout),stderr=pin(stderr),elapsed_seconds=time.monotonic()-started); save()
        need(proc.returncode==0 and not stderr,"native process failed: "+label)
        return stdout
    try:
        bind(Path(__file__))
        portable=module("original_source_gate",bind(here/"portable_input32.py","portable_input32.py"),here/"portable_input32.py")
        inspector=module("original_stack_inspector",bind(here/"inspect_stack.py","inspect_stack.py"),here/"inspect_stack.py")
        inputs=out/"inputs"; inputs.mkdir(); sources=[]
        for name in ("complement.hepta","abi3_wire.hepta"):
            raw=bind(here/name,name); parsed=portable.parse_source(raw,unit=True)
            sources.append((name,raw,parsed)); (inputs/name).write_bytes(raw)
        raw=bind(args.workload,"workload"); (inputs/"workload.json").write_bytes(raw)
        cases=json.loads(raw,object_pairs_hook=unique)["cases"]
        need(len(cases)==290,"all290 frozen cases required")
        request=bytearray(); expected=bytearray(); pairs=[]
        for at in range(0,len(cases),2):
            wide,narrow=cases[at:at+2]
            need(wide["function"]=="adam_scalar64_beta_complement64" and
                 narrow["function"]=="adam_scalar64_beta_complement32","frozen case order")
            need(wide["arguments"]==narrow["arguments"] and len(wide["arguments"])==1,"same beta input")
            beta=wide["arguments"][0]; need(type(beta) is int and 0<=beta<1<<64,"exact uint64 beta")
            words=[]
            for case in (wide,narrow):
                need(case["expected"]["status"]=="returned" and len(case["expected"]["values"])==1,"scalar return")
                word=case["expected"]["values"][0]
                need(type(word) is int and 0<=word<1<<64,"exact uint64 expected word"); words.append(word)
            request.extend(b"HTOWNR01"+struct.pack("<2Q",8,beta))
            expected.extend(b"HTOWNS01"+struct.pack("<3Q",32,*words)+bytes(16))
            pairs.append((beta,words))
        need(len(pairs)==145 and len({beta for beta,_ in pairs})==145,"145 unique inputs")
        (inputs/"native.request.bin").write_bytes(request); (inputs/"native.expected.bin").write_bytes(expected)
        td=out/"toolchain"; td.mkdir(); native_tools={}
        for name in ("stack-module-compiler","stack-linker-session"):
            raw=bind(args.toolchain/name,name); dest=td/name; dest.write_bytes(raw); dest.chmod(0o500)
            bound[dest]=raw; native_tools[name]=dest
        images=[]; all_objects=[]
        for generation in (1,2):
            directory=out/("generation-"+str(generation)); directory.mkdir()
            views=[]; objects=[]; item=dict(generation=generation,units=[]); report["generations"].append(item)
            report["status"]="COMPILING"
            for name,raw,parsed in sources:
                obj=run(native_tools["stack-module-compiler"],raw,directory,name+".compile")
                need(len(obj)<=1<<20 and obj[:6]==b"\x7fELF\x02\x01" and
                     struct.unpack_from("<2H",obj,16)==(1,62),"bounded x86-64 relocatable object")
                view=inspector.inspect(raw,obj)
                need(all(r["decoded_frame"]<=33360 for r in view["records"]),"original native frame limit")
                views.append(view); objects.append(obj)
                (directory/(name+".o")).write_bytes(obj); (directory/(name+".inspection.json")).write_bytes(js(view))
                item["units"].append(dict(name=name,source=pin(raw),object=pin(obj),functions=parsed["functions"],
                    blocks=parsed["blocks"],instructions=parsed["instructions"],imports=sorted(parsed["imports"])))
            budget=inspector.longest(views)
            need(budget["maximum_path_bytes"]<=8384512 and budget["required_stack_bytes"]<=8388608,
                 "original native stack budget")
            item["stack"]=budget
            payload=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"
            payload+=b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
            need(len(objects)<=64 and len(payload)<=32<<20,"original link envelope")
            report["status"]="LINKING"; image=run(native_tools["stack-linker-session"],payload,directory,"link")
            need(len(image)<=16<<20 and image[:6]==b"\x7fELF\x02\x01" and
                 struct.unpack_from("<2H",image,16)==(2,62),"bounded x86-64 executable")
            executable=directory/"beta-complement"; executable.write_bytes(image); executable.chmod(0o500)
            item["image"]=pin(image); images.append(image); all_objects.append(objects); save()
        need(images[0]==images[1] and all_objects[0]==all_objects[1],"paired build whole-byte equality")
        report["paired_native_build_bytes_equal"]=True; report["status"]="EXECUTING"
        observed=run(out/"generation-1"/"beta-complement",bytes(request),out/"execution","complete-workload",native=True)
        need(len(observed)==len(expected)==6960,"145 complete response frames")
        for i,(beta,words) in enumerate(pairs):
            frame=observed[i*48:(i+1)*48]
            need(frame[:16]==b"HTOWNS01"+struct.pack("<Q",32) and frame[32:]==bytes(16),"exact framing and padding")
            actual=struct.unpack_from("<2Q",frame,16)
            for kind,w,v in zip(("64","32"),words,actual):
                report["cases"].append(dict(index=len(report["cases"]),beta_bits=beta,
                    function="adam_scalar64_beta_complement"+kind,expected_word=w,actual_word=v,exact_word_equal=w==v))
        report["differences"]=sum(not row["exact_word_equal"] for row in report["cases"]); save()
        need(report["differences"]==0 and observed==expected,"native independent oracle mismatch")
        for path,raw in bound.items(): need(read(path)==raw,"input/tool changed: "+str(path))
        for i,image in enumerate(images,1):
            need(read(out/("generation-"+str(i))/"beta-complement")==image,"native executable changed")
        report.update(status="PASS_NATIVE_ABI3_COMPONENT",complete_frozen_cases=290,unique_input_frames=145,
            response=pin(observed),all_inputs_unchanged=True,inputs={str(p):pin(r) for p,r in bound.items()},
            scope="Exact ABI3 compiler and HIA session linker; scalar beta complement component only.")
        save()
        print(json.dumps({k:report[k] for k in ("status","complete_frozen_cases","unique_input_frames","differences",
                         "paired_native_build_bytes_equal","response")}|{"native":pin(images[0])},sort_keys=True))
        return 0
    except Exception as error:
        report.update(status="FAIL_NATIVE_ABI3_COMPONENT_STAGE",error_type=type(error).__name__,
                      error=str(error),traceback=traceback.format_exc()); save()
        print(json.dumps(dict(status=report["status"],error=str(error))),file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())

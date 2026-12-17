#!/usr/bin/env python3
"""Stream every original of the completed linker CI and join actual processes."""
import argparse, hashlib, json, os, stat, statistics, struct, zipfile
from pathlib import Path, PurePosixPath

PIN=(36417610,"d50c75f46aa94558cdfca4f9fc1fd1185d68478da43ae84504cdb987a643b750")
RUN="/home/runner/work/_temp/lookup-hoist-50105385902-1/"
REPO="/home/runner/work/HeptaTorch/HeptaTorch/producer/"
PYTHON="/opt/hostedtoolcache/Python/3.12.16/x64/bin/python3.12"
PARENT="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
CANDIDATE="02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
BRIDGE="caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286"
REQUEST={"bytes":13600076,"sha256":"ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100"}
OUTPUT={"bytes":10674176,"sha256":"b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893"}

def need(ok, why):
    if not ok: raise ValueError(why)
def identity(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def digest_file(p):
    h=hashlib.sha256(); size=0
    with p.open("rb") as f:
        while b:=f.read(65536):h.update(b);size+=len(b)
    return {"bytes":size,"sha256":h.hexdigest()}
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--recover-inputs",type=Path)
    a=ap.parse_args(); a.output.mkdir(parents=True,exist_ok=False)
    archive=digest_file(a.archive)
    need((archive["bytes"],archive["sha256"])==PIN,"complete original ZIP")
    with a.archive.open("rb") as f:
        f.seek(max(0,archive["bytes"]-65557));start=f.tell();tail=f.read()
    pos=tail.rfind(b"PK\x05\x06");need(pos>=0 and pos+22<=len(tail),"ZIP EOCD")
    e=struct.unpack_from("<4s4H2LH",tail,pos)
    need(start+pos+22+e[-1]==archive["bytes"],"exact ZIP EOF")
    need(e[1]==e[2]==0 and e[3]==e[4]==153 and e[5]+e[6]==start+pos,"entire ZIP directory")
    rows={};data={}
    with zipfile.ZipFile(a.archive) as z:
        for m in z.infolist():
            p=PurePosixPath(m.filename);mode=m.external_attr>>16
            need(not p.is_absolute() and ".." not in p.parts and "\\" not in m.filename and str(p)==m.filename,"canonical member")
            need(m.filename not in rows and not m.is_dir() and stat.S_ISREG(mode),"unique regular member")
            h=hashlib.sha256();size=0;parts=[]
            keep=m.filename.endswith((".json","birth.proc-stat.bin"))
            with z.open(m) as f:
                while b:=f.read(65536):
                    h.update(b);size+=len(b)
                    if keep:parts.append(b)
                need(f.read(1)==b"","complete member EOF")
            need(size==m.file_size,"complete member bytes")
            rows[m.filename]={"bytes":size,"sha256":h.hexdigest(),"mode":stat.S_IMODE(mode),"crc32":m.CRC}
            if keep:data[m.filename]=b"".join(parts)
    need(len(rows)==153 and sum(v["bytes"] for v in rows.values())==191941543,"full member inventory")
    def js(n):return json.loads(data[n])
    def match(n,pin,mode=False):
        for k in ("bytes","sha256","mode") if mode else ("bytes","sha256"):
            need(rows[n][k]==pin[k],n+" "+k)
    def name(path):
        if path.startswith(RUN):return path[len(RUN):]
        if path.startswith(REPO):
            rel=path[len(REPO):]
            return "original-inputs/actual-runner.py" if rel=="tools/ci/linker_lookup_hoist_v1/run.py" else "original-inputs/"+rel
        if path==PYTHON:return "stages/01-fresh-native-build/actual-python.bin"
        raise ValueError("unmapped actual path "+path)
    for prefix in ("","new-build/","benchmark/"):
        c=js(prefix+"custody.json")
        expected={n[len(prefix):] for n in rows if n.startswith(prefix)}-{"custody.json"}
        need(c["self_exclusions"]==["custody.json"] and set(c["files"])==expected,"whole custody "+prefix)
        need(c["file_count"]==len(expected) and c["complete_bytes"]==sum(rows[prefix+n]["bytes"] for n in expected),"custody counts")
        for n,v in c["files"].items():match(prefix+n,v,True)
    report=js("report.json");build=js("new-build/build.json");bench=js("benchmark/benchmark.json");plan=js("source-plan.json")
    need(report["status"]=="PASS_NEW_HIA_BUILD_AND_SIX_EXACT_REQUEST_RUNS" and report["new_native_processes"]==10,"actual hosted success")
    need(build["actual_native_processes"]==4 and bench["actual_native_processes"]==6,"four plus six")
    need(plan["fixed_files"]==21 and plan["status"]=="PASS_FIXED_SOURCE_PLAN_NO_NATIVE_EXECUTION","full fixed plan")
    match("original-inputs/actual-runner.py",{"bytes":11407,"sha256":"38ab74bfba353d50280434efd7965d052bcfdb7282da94373f4a8f2dd3373403"})
    match("new-build/build.json",report["build"]);match("benchmark/benchmark.json",report["benchmark"])
    copied_modes={}
    for d in (report,build,bench):
        need(d["all_complete_inputs_unchanged"] is True,"before/after full input custody")
        for path,pin in d["inputs"].items():
            n=name(path);need(stat.S_IMODE(pin["physical"]["st_mode"])==pin["mode"],"source recorded mode")
            match(n,pin,path.startswith(RUN))
            if not path.startswith(RUN):
                need(rows[n]["mode"]==(0o400 if path.startswith(REPO) else 0o644),"retained copy mode")
                copied_modes[n]={"source_mode":pin["mode"],"retained_mode":rows[n]["mode"]}
    for variant,h in (("parent",PARENT),("candidate",CANDIDATE)):
        match("new-build/"+variant+"-linker",{"bytes":450560,"sha256":h})
        match("new-build/"+variant+"-linker",build["products"][variant])
    need(bench["exact_input"]==REQUEST and bench["exact_output"]==OUTPUT,"original exact request/output")
    match("exact-original-request.bin",REQUEST)
    births=set();joined=[]
    def process(prefix,expected,native):
        t=js(prefix+"/terminal.json");q=js(prefix+"/request.json")
        need(all(expected.get(k)==v for k,v in t.items()),"aggregate embeds complete original terminal")
        need(t["started"] and t["exit_code"]==0 and not t["timed_out"] and t["stdout_EOF"] and t["stderr_EOF"],"actual success and dual EOF")
        need(t["elapsed_seconds"]<=t["deadline_seconds"] and t["stderr"]["bytes"]==0,"deadline/empty stderr")
        for k in ("argv","cwd","deadline_seconds","environment"):need(q[k]==t[k],"request/terminal "+k)
        for k in ("stdout","stderr"):match(prefix+"/"+k+".bin",t[k])
        match(prefix+"/birth.proc-stat.bin",t["birth"])
        b=data[prefix+"/birth.proc-stat.bin"];v=b[b.rfind(b")")+2:].split()
        need(int(b.split(b" ",1)[0])==t["pid"] and int(v[1])==t["parent_pid"] and int(v[19])==t["start_ticks"],"actual kernel birth identity")
        key=(t["pid"],t["start_ticks"]);need(key not in births,"separate process identity");births.add(key)
        if native:
            need(t["actual_executable_observed"] and t["shell"] is False and t["actual_proc_exe"]==t["tool"],"actual native exe")
            need(q["tool"]==t["tool"] and q["input"]==t["input"],"complete original native request")
            match(prefix+"/actual-exe.bin",t["tool"]);match(prefix+"/input.bin",t["input"]);match(name(t["argv"][0]),t["tool"])
        else:match(prefix+"/actual-python.bin",t["actual_python"])
        joined.append({"prefix":prefix,"pid":t["pid"],"parent_pid":t["parent_pid"],"start_ticks":t["start_ticks"],"native":native,"terminal":identity(data[prefix+"/terminal.json"])})
        return t
    for n,t in zip(("01-fresh-native-build","02-exact-request-comparison"),report["stages"],strict=True):process("stages/"+n,t,False)
    need([p["label"] for p in build["processes"]]==["compile-parent","link-parent","compile-candidate","link-candidate"],"build order")
    for p in build["processes"]:
        t=process("new-build/processes/"+p["label"],p,True)
        need(t["parent_pid"]==report["stages"][0]["pid"] and t["deadline_seconds"]==120,"build parent/deadline")
        need(t["tool"]["sha256"]==(COMPILER if p["label"].startswith("compile-") else BRIDGE),"fixed HIA bootstrap")
    variants=["parent","candidate","candidate","parent","parent","candidate"];elapsed={"parent":[],"candidate":[]}
    need(bench["exact_order"]==variants,"original alternating order")
    for i,(v,p,r) in enumerate(zip(variants,bench["processes"],bench["results"],strict=True),1):
        prefix="benchmark/processes/%02d-%s"%(i,v);t=process(prefix,p,True)
        need(t["parent_pid"]==report["stages"][1]["pid"] and t["deadline_seconds"]==30,"comparison parent/deadline")
        need(t["input"]==REQUEST and t["stdout"]==OUTPUT,"entire input/output")
        need(t["tool"]["sha256"]==(PARENT if v=="parent" else CANDIDATE),"comparison native variant")
        need(r=={"actual_pid":t["pid"],"elapsed_seconds":t["elapsed_seconds"],"exact_output":True,"exit_code":0,"start_ticks":t["start_ticks"],"timed_out":False,"variant":v},"exact compact actual result")
        need(js(prefix+"/comparison.json")=={"exact_original_output":True,"expected_output":OUTPUT,"original_deadline_seconds":30,"variant":v},"original output comparison")
        elapsed[v].append(t["elapsed_seconds"])
    pm=statistics.median(elapsed["parent"]);cm=statistics.median(elapsed["candidate"])
    need(pm==bench["parent_completed_median_seconds"]==report["parent_completed_median_seconds"] and cm==bench["candidate_median_seconds"]==report["candidate_median_seconds"],"actual medians")
    need(pm/cm==bench["completed_median_speedup"]==report["completed_median_speedup"],"actual ratio")
    need(digest_file(a.archive)==archive,"archive unchanged after all reads")
    result={"schema":"heptatorch.linker-lookup-hoist.library-complete-replay.v1","status":"PASS_LIBRARY_ALL_ORIGINALS_AND_ACTUAL_TEN_NATIVE_PROCESS_JOIN","run_id":50105385902,"job_id":154487768283,"archive":dict(archive,filename=a.archive.name),"reader":digest_file(Path(__file__)),"regular_members":153,"complete_member_bytes":191941543,"all_member_SHA_mode_CRC_EOF":True,"zip_exact_EOF":True,"actual_native_processes":10,"actual_python_stages":2,"fixed_plan_files":21,"parent_median_seconds":pm,"candidate_median_seconds":cm,"host_specific_ratio":pm/cm,"post_library_materialization_replay":True,"native_or_reference_executed_by_reader":False,"original96_rerun":False,"bootstrap_compiler_rebuilt":False,"bootstrap_bridge_rebuilt":False,"whole_pytorch_complete":False,"files":rows,"external_input_copy_modes":copied_modes,"actual_processes":joined,"local_library_xattrs":{k:os.getxattr(a.archive,k).decode() for k in os.listxattr(a.archive) if k.startswith("user.library-")}}
    need(result["local_library_xattrs"]["user.library-file-id"]=="libfile_fde3_f-86ee974241408191adcf7cc0a10f9098_8da960a3c0b48191a74898256d846263","same Library artifact")
    if a.recover_inputs:
        a.recover_inputs.mkdir(parents=True,exist_ok=False);restored={}
        with zipfile.ZipFile(a.archive) as z:
            for n in rows:
                if not n.startswith("original-inputs/"):continue
                relative=n.removeprefix("original-inputs/")
                if relative=="actual-runner.py":relative="tools/ci/linker_lookup_hoist_v1/run.py"
                p=a.recover_inputs/relative;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(n) as f,p.open("xb") as out:
                    while b:=f.read(65536):out.write(b)
                p.chmod(0o644);need(digest_file(p)=={k:rows[n][k] for k in ("bytes","sha256")},"full recovered source/input")
                restored[relative]=digest_file(p)
        result["source_recovery"]={"files":restored,"historical_execution_transferred":False}
    for n in ("report.json","new-build/build.json","benchmark/benchmark.json","source-plan.json"):
        p=a.output/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data[n])
    save(a.output/"complete-replay.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("files","external_input_copy_modes","actual_processes","source_recovery")},sort_keys=True))
if __name__=="__main__":main()


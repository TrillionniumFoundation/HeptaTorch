#!/usr/bin/env python3
"""Read-only join of actual 37 hosted stages against the fully read original PAX.

This does not rerun HIA, Torch, build-admission programs or Owner interpreters.
Unchanged original terminal predicate functions run with explicitly mapped archive IO.
Every hash used below belongs to the complete prior whole-member PAX read.
"""
import argparse,ast,copy,hashlib,json,os,stat,time,traceback,types
from pathlib import Path,PurePosixPath

SOURCE="d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
NATIVE="ffc6576d0f2b535fb2baf16b5a7f64afff409e5b169b4e276e84c0b02e78d01b"
RUN=49987544063
HOST_BASE="/home/runner/work/HeptaTorch/HeptaTorch/hia2764-f64-boundaries/"
EMPTY=hashlib.sha256(b"").hexdigest()
BUILDS=[2671,2678,2699,2711,2712,2713,2764]
EXPECTED_UNITS=[51,51,52,52,52,52,53]

def need(test,why):
    if not test: raise ValueError(why)
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def hashbytes(raw):return hashlib.sha256(raw).hexdigest()
def file_identity(path):
    h=hashlib.sha256();n=0
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
    return dict(bytes=n,sha256=h.hexdigest())

class Archive:
    def __init__(self,root):
        self.root=root
        self.selected=json.loads((root/"selected/selected-files.json").read_bytes())
        self.rows={}
        with (root/"rolling-full-PAX/complete-readback-members.jsonl").open() as f:
            for line in f:
                row=json.loads(line);name=row["path"]
                need(name not in self.rows,"unique complete PAX member "+name)
                self.rows[name]=row
        self.used=set();self.pin_checks=0
    def normalize(self,name):
        name=str(name)
        if name.startswith(HOST_BASE+"HeptaTorch/"):
            return "execution/coordinator-producers/"+name[len(HOST_BASE+"HeptaTorch/"):]
        if name.startswith(HOST_BASE+"execution/"):
            return name[len(HOST_BASE):]
        need(not name.startswith("/"),"explicit captured namespace required "+name)
        need(".." not in PurePosixPath(name).parts,"safe original member name")
        return name
    def row(self,name):
        name=self.normalize(name);need(name in self.rows,"member exists "+name);self.used.add(name)
        return self.rows[name]
    def pin(self,name,pin):
        row=self.row(name);need(row["type"]=="file","whole ordinary file "+str(name))
        need("sha256" in pin and "bytes" in pin,"complete byte identity "+str(name))
        need(all(row[k]==pin[k] for k in ("bytes","sha256")),"whole captured byte identity "+str(name))
        if "mode" in pin:need(row["mode"]==pin["mode"],"whole captured mode "+str(name))
        self.pin_checks+=1
        return dict(bytes=row["bytes"],sha256=row["sha256"])
    def identity(self,name):
        row=self.row(name);need(row["type"]=="file","ordinary original stream")
        return {k:row[k] for k in ("bytes","sha256")}
    def raw(self,name):
        name=self.normalize(name);need(name in self.selected,"explicitly recovered complete original "+name)
        entry=self.selected[name];p=self.root/"selected"/entry["content_file"]
        raw=p.read_bytes();self.pin(name,dict(bytes=len(raw),sha256=hashbytes(raw),mode=stat.S_IMODE(p.stat().st_mode)))
        need(entry["original"]==self.rows[name],"selected original equals complete PAX member")
        return raw
    def json(self,name):return json.loads(self.raw(name))
    def census(self,prefix,expected,complete=True):
        prefix=self.normalize(prefix).rstrip("/")+"/"
        for name,pin in expected.items():self.pin(prefix+name,pin)
        actual={n[len(prefix):] for n,r in self.rows.items() if n.startswith(prefix) and r["type"]=="file"}
        if complete:need(actual==set(expected),"complete original file census "+prefix)
        return dict(files=len(expected),bytes=sum(x["bytes"] for x in expected.values()))
    def bytes_equal(self,*names):
        raw=self.raw(names[0]);need(all(self.raw(n)==raw for n in names[1:]),"complete original before/after byte equality "+str(names))
        return dict(bytes=len(raw),sha256=hashbytes(raw))

class ArchivePath:
    def __init__(self,archive,name):self.archive=archive;self.name=str(name)
    def __truediv__(self,part):return ArchivePath(self.archive,self.name+"/"+str(part))
    def read_bytes(self):return self.archive.raw(self.name)
    def __str__(self):return self.name

def extract_functions(source,wanted):
    tree=ast.parse(source);lines=source.splitlines(keepends=True);found={}
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name in wanted:
            need(not node.decorator_list,"original terminal has no detached decorator")
            found[node.name]="".join(lines[node.lineno-1:node.end_lineno])
    need(set(found)==set(wanted),"complete named original functions")
    return found

def source_context(archive,output):
    paths={
        "core":archive.root/"reader/core-run.py",
        "phase":archive.root/"reader/phase-run.py",
    }
    sources={k:p.read_text() for k,p in paths.items()}
    roots={"core":archive.json("execution/report.json")["source_inputs"],
           "phase":archive.json("execution/clone-coexistence/report.json")["source_inputs"]}
    proof={}
    for k,s in sources.items():
        actual=dict(bytes=len(s.encode()),sha256=hashbytes(s.encode()))
        matches=[p for p,v in roots[k].items() if v==actual]
        need(len(matches)==1,"one exact captured original "+k+" coordinator")
        archive.pin("execution/coordinator-producers/"+matches[0],actual)
        proof[k]=dict(path=matches[0],**actual)
    funcs={}
    for k,names in [("core",["complete_process","qualify_report"]),
                    ("phase",["qualify_comparison","qualify_f64_clone"])]:
        fs=extract_functions(sources[k],names)
        proof[k]["complete_unmodified_function_bodies"]={n:dict(bytes=len(s.encode()),sha256=hashbytes(s.encode())) for n,s in fs.items()}
        funcs.update(fs)
    cases_path="execution/coordinator-producers/tests/common2712_f64_seed_reference_v3/cases.py"
    cases_raw=archive.raw(cases_path);cases=types.ModuleType("complete_captured_cases")
    exec(compile(cases_raw,cases_path,"exec"),cases.__dict__)
    need(len(cases.cases())==24 and sum(x["target"]=="direct" for x in cases.cases())==10,"fixed complete cases")
    observed=archive.json("execution/joint-cold-observation/report.json")["observed_execution"]
    def loader(path,name):
        need(str(path)==cases_path,"only complete fixed case module may be loaded")
        return cases
    phase_tree=ast.parse(sources["phase"]);typed={}
    for node in phase_tree.body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name) and target.id in ("TYPED_NATIVE","TYPED_SOURCE"):
                    typed[target.id]=ast.literal_eval(node.value)
    need(set(typed)=={"TYPED_NATIVE","TYPED_SOURCE"},"complete original typed constants")
    env=dict(need=need,json=json,SOURCE=SOURCE,
             gate_binding=lambda:types.SimpleNamespace(execution=lambda:observed),
             identity=lambda p:archive.identity(str(p)),
             REFERENCE=ArchivePath(archive,str(PurePosixPath(cases_path).parent)),load=loader,**typed)
    combined="\n".join(funcs.values())
    (output/"unchanged-terminal-functions.py").write_text(combined)
    exec(compile(combined,"complete-original-terminal-functions","exec"),env)
    proof["IO_context"]={
      "original_function_bodies_changed":False,
      "read_bytes":"exact selected original bytes, full SHA and mode tied to all-member PAX index",
      "identity":"full-member SHA already actually read from original archive; no reexecution claim",
      "gate_binding.execution":"entire actual joint observation, checked against build/source/ELF members",
      "load":"only entire original fixed24 cases module",
      "full_original_check_results_or_Owner_model_reexecuted_here":False,
    }
    return env,proof,typed

def check_source_census(a,report,prefix):
    count=0
    for name,pin in report.items():
        original=pin
        path=prefix.rstrip("/")+"/"+name
        if isinstance(pin,str):
            need(len(pin)==64 and all(c in "0123456789abcdef" for c in pin),"exact historical SHA-only producer pin")
            pin=dict(bytes=a.row(path)["bytes"],sha256=pin)
        a.pin(path,pin);count+=1
    return count

def check_build(a,number,expected_units):
    base=f"execution/common{number}-build";native=base+"/native"
    d=a.json(native+"/build.json");outer=a.json(base+"/build.json")
    need(d["schema"]=="heptatorch.complete-runtime-build.v1" and d["status"]=="PASS_NATIVE_BUILD_ONLY","original native build status")
    need(d["functions"]==d["complete_core_bodies_matched"]==number and d["units_planned"]==len(d["units"])==expected_units,"whole unit/function census")
    need(d["objects_reused"] is False and d["all_inputs_unchanged"] is True and d["link_exit"]==0,"fresh full object compilation")
    need(d["runtime_qualified"] is False and d["result_executable_executed"] is False and d["historical_runtime_executed"] is False and d["torch_executed"] is False,"cold build scope")
    need(len(d["processes"])==expected_units+1,"every compile and link process")
    a.pin(base+"/aggregate.hepta",dict(bytes=outer["source"]["bytes"],sha256=d["source_sha256"]))
    a.pin(native+"/runtime.hepta",outer["source"])
    a.pin(native+"/"+d["native_basename"],dict(bytes=d["native_bytes"],sha256=d["native_sha256"]))
    a.pin(outer["native"]["path"],outer["native"])
    a.pin(native+"/manifest.json",dict(bytes=a.row(native+"/manifest.json")["bytes"],sha256=d["manifest_sha256"]))
    for tool,key in [("stack-module-compiler","compiler_sha256"),("stack-linker-session","linker_sha256")]:
        p=native+"/toolchain/"+tool;a.pin(p,dict(bytes=a.row(p)["bytes"],sha256=d[key]))
    for path,pin in d["inputs"].items():a.pin(path,pin)
    unit_summaries=[]
    for u,p in zip(d["units"],d["processes"][:-1]):
        need(u["name"]==p["name"] and u["compiler_exit"]==p["exit_code"]==0 and u["compiler_stderr_bytes"]==p["stderr_bytes"]==0,"each actual compiler")
        need(p["started"] and p["stdout_EOF"] and p["stderr_EOF"],"each full compile EOF")
        need(u["source_sha256"]==p["input_sha256"] and u["object_bytes"]==p["stdout_bytes"] and u["object_sha256"]==p["stdout_sha256"],"source process object join")
        for suffix,pin in [(".hepta",dict(bytes=p["input_bytes"],sha256=p["input_sha256"])),
                           (".o",dict(bytes=u["object_bytes"],sha256=u["object_sha256"])),
                           (".stderr",dict(bytes=0,sha256=EMPTY))]:
            a.pin(native+"/"+u["name"]+suffix,pin)
        unit_summaries.append({k:u[k] for k in ("name","source_sha256","object_bytes","object_sha256")})
    p=d["processes"][-1]
    need(p["name"]=="link" and p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0,"complete actual link process")
    a.pin(native+"/link.request.bin",dict(bytes=p["input_bytes"],sha256=p["input_sha256"]))
    a.pin(native+"/link.stderr",dict(bytes=0,sha256=EMPTY))
    a.pin(native+"/"+d["native_basename"],dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]))
    need(len(outer["processes"])==2 and outer["functions"]==number and outer["units"]==expected_units,"two full builder subprocesses")
    need(outer["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY" and outer["native_executed"] is False and outer["runtime_qualified"] is False,"complete outer native-only status")
    for p in outer["processes"]:
        need(p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and not p["timed_out"] and p["stderr"]["bytes"]==0,"full original outer process")
        for channel in ("stdout","stderr"):a.pin(p[channel]["path"],p[channel])
    need(d["stack"]["required_stack_bytes"]==d["stack"]["maximum_path_bytes"]+d["stack"]["reserved_helper_and_startup_bytes"],"full stack accounting")
    return dict(functions=number,units=expected_units,compile_link_processes=expected_units+1,declared_inputs=len(d["inputs"]),source_sha256=d["source_sha256"],native=dict(bytes=d["native_bytes"],sha256=d["native_sha256"]),all_units=unit_summaries,objects_reused=False,all_declared_inputs_sources_objects_process_streams_and_ELF_matched=True)

def check_stages(a,env,scope,report,plan,f32_results):
    base="execution" if scope=="core" else "execution/clone-coexistence"
    expected=23 if scope=="core" else 14
    need(len(plan["stages"])==len(report["processes"])==expected,"all planned "+scope+" stages")
    need(a.json(base+"/completed-processes.json")==report["processes"],"all complete receipts in original top report")
    limits=report["hosted_resource_profile"] if scope=="core" else report["original_process_resource_profile"]
    need([limits[k] for k in ("startup_disk_bytes","startup_memory_bytes","disk_reserve_bytes","memory_reserve_bytes","group_output_cap_bytes","stop_before_group_bytes")]==[8*1024**3,3*1024**3,2*1024**3,2*1024**3,4*1024**3,7*1024**3//2],"original exact hosted resource profile")
    out=[]
    for planned,record in zip(plan["stages"],report["processes"]):
        stage=copy.deepcopy(planned)
        need(stage["name"]==record["name"],"complete original stage order")
        if stage.get("complete_original_population"):
            population=f32_results[stage["complete_original_population"]]
            stage["argv"]+=["--expected-frames",str(population["frames"]),"--expected-witnesses",str(population["owners"])]
            stage["actual_complete_original_population"]=population
        if "bind_actual_native_report_sha256_at_execution" in stage:
            observed=a.identity("execution/"+stage["bind_actual_native_report_sha256_at_execution"])
            stage["argv"]+=["--native-report-sha256",observed["sha256"]];stage["actual_native_report"]=observed
        receipt=record["receipt"];expected_exit=record.get("expected_exit",0)
        need(receipt["argv"]==stage["argv"] and receipt["timeout_seconds"]==stage["timeout_seconds"] and expected_exit==0,"entire actual argv, timeout and original expected exit")
        request=encoded(stage)
        a.pin(base+"/requests/"+stage["name"]+".json",dict(bytes=len(request),sha256=hashbytes(request)))
        directory=ArchivePath(a,base+"/processes/"+stage["name"])
        env["complete_process"](receipt,directory,expected_exit)
        rr=a.json(str(directory/"resource-report.json"))
        need(receipt.get("resource_violation") is None and rr["actual_process_resource_violation"] is None and rr["final_resource_violation"] is None and rr["profile"]==limits,"unchanged actual resource predicates "+stage["name"])
        for k in ("initial","final","minima"):
            need(rr[k]["disk_free_bytes"]>=limits["disk_reserve_bytes"] and rr[k]["memory_available_bytes"]>=limits["memory_reserve_bytes"],"all sampled resource reserves "+stage["name"])
        for k in ("initial","final","peaks"):
            need(rr[k]["group_allocated_bytes"]<=limits["group_output_cap_bytes"] and rr[k]["group_logical_bytes"]<=limits["group_output_cap_bytes"],"all full group output accounting "+stage["name"])
        need(rr["complete_original_process_inverse"]["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"] is True,"entire original cleanup logic")
        out.append(dict(name=stage["name"],elapsed_seconds=receipt["elapsed_seconds"],exit_code=0,stdout_bytes=receipt["stdout_bytes"],stdout_sha256=receipt["stdout_sha256"],stderr_bytes=0,two_EOF=True,resource_sample_count=rr["sample_count"],complete_argv_request_stream_and_resource_join=True))
    return out

def reference_report(a,directory,cases,calls,collector_sha=None):
    p="execution/"+directory;d=a.json(p+"/report.json")
    need(d["cases"]==cases and d["calls"]==calls and d["cpu_capability"]=="AVX2" and d["threads"]==d["interop_threads"]==1,"actual fixed reference case/thread population")
    need(d["torch_version"]=="2.15.0+cpu" and d["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","exact actual reference wheel version")
    need(d.get("torch_executed",d.get("actual_Torch_executed")) is True and d["native_executed"] is False,"actual Torch versus native provenance")
    need(d["loaded_members_before"]==d["loaded_members_after"],"every original loaded library incarnation unchanged")
    for path,pin in d["loaded_members_before"].items():a.pin(pin["path"],pin)
    check_source_census(a,d["source_files"],p+"/producer")
    ob=p+"/observations.jsonl.gz";a.pin(ob,dict(bytes=a.row(ob)["bytes"],sha256=d["observations_sha256"]))
    return {k:d[k] for k in ("status","cases","calls","torch_version","torch_git","cpu_capability","threads","interop_threads")}

def main(args):
    out=Path(args.output);need(not out.exists(),"fresh evidence output");out.mkdir()
    started=time.monotonic();a=Archive(Path(args.root));checks={}
    try:
        rolling=json.loads((a.root/"rolling-final.json").read_bytes())
        need(rolling["status"].startswith("PASS"),"actual rolling terminal")
        for name,entry in a.selected.items():a.raw(name)
        need(len(a.rows)==55312 and sum(r["type"]=="file" for r in a.rows.values())==48705 and sum(r.get("bytes",0) for r in a.rows.values())==2692932527,"entire actual original member census")
        env,source_proof,typed=source_context(a,out);checks["unmodified_terminal_source"]=source_proof
        core=a.json("execution/report.json");phase=a.json("execution/clone-coexistence/report.json")
        need(core["status"]=="PASS_SEVEN_FRESH_COLD_BUILDS_COMPLETE24_REFERENCE_AND_DIRECT10_NATIVE_FULL_PURE","exact original full core status")
        need(phase["status"]=="PASS_SAME_JOINT2764_ELF_TYPED4_COMPLETE_F32_8_300_AND_F64_CLONE2_WITH_ORIGINAL_PURE","exact original phase status")
        need(core["functions"]==phase["functions"]==2764 and core["source_sha256"]==phase["source_sha256"]==SOURCE,"same original image source")
        candidate=dict(bytes=10498048,sha256=NATIVE)
        need(core["native_sha256"]==NATIVE and phase["native"]==candidate,"same complete final ELF")
        checks["builds"]=[check_build(a,n,c) for n,c in zip(BUILDS,EXPECTED_UNITS)]
        need(checks["builds"][-1]["native"]==candidate,"actual final native build identity")
        need(core["complete_cold_builds"]==BUILDS and core["all_current_objects_cold_compiled"] is True,"entire seven fresh cold chain")
        checks["source_inputs"]={
          "core":check_source_census(a,core["source_inputs"],"execution/coordinator-producers"),
          "phase":check_source_census(a,phase["source_inputs"],"execution/clone-coexistence/producer")}
        f32=a.json("execution/clone-coexistence/complete-original-f32-results.json")
        checks["core_stages"]=check_stages(a,env,"core",core,a.json("execution/plan.json"),f32)
        checks["phase_stages"]=check_stages(a,env,"phase",phase,a.json("execution/clone-coexistence/plan.json"),f32)
        checks["references"]={}
        for d,c,n in [("fresh-f64-reference",24,96),("fresh-reference8",8,40),("fresh-reference300",300,1500),("fresh-f64-clone-reference",2,8)]:
            checks["references"][d]=reference_report(a,d,c,n)
        native=a.json("execution/f64-native/report.json");pure=a.json("execution/f64-replay/report.json")
        checks["direct10"]={mode:env["qualify_report"](d,mode) for mode,d in [("native",native),("replay",pure)]}
        need(native["results"]==pure["results"] and native["source_files"]==pure["source_files"] and native["reference"]==pure["reference"],"every native direct10 value and original predicate equals full raw replay")
        for directory,d in [("f64-native",native),("f64-replay",pure)]:
            check_source_census(a,d["source_files"],"execution/"+directory+"/producer")
            a.census("execution/fresh-f64-reference",d["reference_files"])
        need(isinstance(pure["original_native_files"],dict),"entire original native file census in replay")
        checks["direct10_raw"]=a.census("execution/f64-native",pure["original_native_files"])
        before_names=["execution/"+d+"/"+n for d in ("f64-native","f64-replay") for n in ("complete-build-before.json","complete-build-after.json")]
        before_names+=["execution/clone-coexistence/complete-seven-build-before.json","execution/clone-coexistence/complete-seven-build-after.json"]
        checks["same_complete_seven_build_admission"]=a.bytes_equal(*before_names)
        admission=a.json(before_names[0]);need(admission["native_sha256"]==NATIVE and admission["source_sha256"]==SOURCE and admission["functions"]==2764,"actual whole seven-build admission identity")
        need(admission["actual_execution_lock"]==a.json("execution/joint-cold-observation/report.json")["observed_execution"],"actual generated final observation")
        for folder,key,number in [("cold-observation","generated_observed_input",2711),("layout-cold-observation","new_generated_layout_input",2713),("joint-cold-observation","new_generated_joint_input",2764)]:
            a.pin("execution/"+folder+"/observed-execution-lock.json",core[key])
            observed=a.json("execution/"+folder+"/observed-execution-lock.json")
            build=next(x for x in checks["builds"] if x["functions"]==number)
            need(observed["functions"]==number and observed["source_sha256"]==build["source_sha256"] and observed["native_sha256"]==build["native"]["sha256"],"each entire generated lock follows actual cold image")
        complete_core=a.json("execution/clone-coexistence/complete-original-direct10-before.json")
        need(complete_core==core["complete_results"]==a.json("execution/clone-coexistence/complete-original-direct10-after.json"),"original complete check_results repeated identically before/after all phase populations")
        need(complete_core["complete_admission"]==checks["same_complete_seven_build_admission"] and complete_core["populations"]==checks["direct10"],"complete terminal joins recompute original output")
        need(complete_core["remaining14_native_qualification_claimed"] is False and complete_core["old_four_case_qualification_transferred"] is False,"fixed direct-only scope")
        for key,folder in [("actual_joint_cold_observation","joint-cold-observation"),("actual_layout_cold_observation","layout-cold-observation")]:
            need(complete_core[key]==a.json("execution/"+folder+"/report.json"),"whole observed cold report retained")
        need(complete_core["complete_boundary_source"]==a.json("execution/complete-boundary-source.json"),"full source/corruption result retained")
        comparisons={}
        for name in ("typed-normal4","f32-probe8","f32-full300"):
            d=a.json("execution/clone-coexistence/native-comparison/"+name+"/report.json")
            comparisons[name]=env["qualify_comparison"](d,name,candidate)
            need(phase["comparisons"][name]==d,"full comparison source report joined")
            for row in d["results"]:
                a.pin(row["source"]+"/transport/requests.frames.bin",row["inputs"]["requests"])
                a.pin(row["source"]+"/transport/responses.frames.bin",row["inputs"]["responses"])
        checks["comparisons"]={n:{k:d[k] for k in ("sessions_per_image","native_processes","frames_per_image","original_owner_witnesses","full_owner_bytes_compared")} for n,d in comparisons.items()}
        checks["original_censuses"]={}
        for name,census in a.json("execution/clone-coexistence/all-original-evidence-before.json").items():
            prefix="execution/clone-coexistence/" if name in ("typed-capsule","normal4-originals") else "execution/"
            checks["original_censuses"][name]=a.census(prefix+name,census)
        for name,census in a.json("execution/clone-coexistence/all-f64-clone-evidence-before.json").items():
            checks["original_censuses"][name]=a.census("execution/"+name,census)
        typed_base="execution/clone-coexistence/typed-capsule/"
        restored_base="execution/clone-coexistence/normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored/cloud-candidate2732-v1/paired-v1/"
        for left,right,key in [("runtime/aggregate.hepta","composed/aggregate.hepta","TYPED_SOURCE"),("native/heptatorch","native-first/heptatorch","TYPED_NATIVE")]:
            x=a.identity(typed_base+left);need(x==a.identity(restored_base+right) and x["sha256"]==typed[key],"entire two independent original typed packages agree")
        for name,count,frames,owners in [("probe8",8,240,320),("full300",300,9000,12000)]:
            n=a.json("execution/"+name+"-native/report.json");p=a.json("execution/"+name+"-pure/report.json");v=f32[name]
            need([n[k] for k in ("cases","sessions","frames","owner_observations","backward_calls","clone_calls")]==[count,count*2,frames,owners,count*4,count],"entire original F32 native census")
            need([p[k] for k in ("cases","sessions","frames","owners","backward_calls","clone_calls")]==[count,count*2,frames,owners,count*4,count],"entire original F32 pure census")
            need(n["numerical_qualification"] is False,"original preexisting native flag remains false; no reclassification")
            need(n["all_original_failures_still_preserved"] and n["all_original_numeric_Owner_Version_layout_graph_and_rollback_predicates_unchanged"],"every original predicate/failure preserved")
            need(all(p[k] is True for k in ("all_CAS_bytes_and_gzip_EOF_checked","all_original_native_compatibility_failures_preserved","complete_original_execute_and_all_Owner_predicates_reused","independent_complete_wire_reader_reused")),"actual entire original pure predicates")
            need(p["native_executed"] is False and p["Torch_executed"] is False,"original pure did not execute native/Torch")
            need(p["native_report_sha256"]==a.identity("execution/"+name+"-native/report.json")["sha256"],"pure binds exact original native report")
            need(v["native_report"]==a.identity("execution/"+name+"-native/report.json") and v["pure_report"]==a.identity("execution/"+name+"-pure/report.json"),"complete original F32 qualifier pins")
            check_source_census(a,n["source_files"],"execution/"+name+"-native/producer")
            check_source_census(a,p["replay_producers"],"execution/"+name+"-pure/producer")
            a.census("execution/fresh-reference"+str(count),v["reference_files"])
            for k in ("cases","sessions","frames","owners","backward_calls","clone_calls"):
                need(v[k]==p[k],"whole original F32 final summary")
        need(phase["original_f32_results"]==f32,"whole original F32 report retained")
        installed=f32["full300"]["full_original_installation_reader"]
        need(installed["status"]=="PASS_COMPLETE_IMMUTABLE_INSTALLATION_READBACK" and installed["immutable_files"]==12567 and installed["immutable_bytes"]==751277549 and installed["before_after_equal"] and installed["full_gzip_EOF"] and installed["original_mapping_reader_unchanged"],"actual original full installation reader scope")
        for name,pin in installed["all_captured_members"].items():a.pin("execution/fresh-reference300/"+name,pin)
        clone_n=a.json("execution/f64-clone-native/report.json");clone_p=a.json("execution/f64-clone-replay/report.json")
        clone=env["qualify_f64_clone"](clone_n,clone_p,candidate)
        need(clone==phase["original_f64_clone_results"]==a.json("execution/clone-coexistence/complete-original-f64-clone-results.json"),"whole original clone2 terminal recomputed")
        checks["f64_clone2"]=clone
        for name,d in [("f64-clone-native",clone_n),("f64-clone-replay",clone_p)]:check_source_census(a,d["source_files"],"execution/"+name+"/producer")
        need(phase["complete_seven_build_before_after_equal"] and phase["complete_direct10_before_after_equal"] and phase["complete_f64_clone_source_native_pure_unchanged"],"all original parent/candidate/reference custody")
        need(phase["typed_Torch_reference_is_archived"] and phase["retained_original_typed_pure_reexecuted"],"archived typed reference and actual pure scope")
        need(core["full_original35_qualified"] is False and core["full_pytorch_rewrite_complete"] is False and phase["full_pytorch_rewrite_complete"] is False and phase["prior_qualification_transferred"] is False,"no unexecuted global contract or transferred qualification")
        need(core["original_historical_failures_reclassified"] is False and core["original_local_guards_modified"] is False,"original failed records and guards preserved")
        result=dict(schema="heptatorch.common2764.hosted37.whole-artifact-semantic-join.v1",status="PASS_ALL37_ACTUAL_STAGES_SEVEN_COLD_IMAGES_AND_COMPLETE_ORIGINAL_POPULATION_JOINS",
          run_id=RUN,source_sha256=SOURCE,native=candidate,functions=2764,checks=checks,
          total_compile_link_processes=sum(x["compile_link_processes"] for x in checks["builds"]),
          total_native_units=sum(x["units"] for x in checks["builds"]),core_stages=23,phase_stages=14,
          all_original_selected_files_rehashed=len(a.selected),complete_original_pax_members=len(a.rows),complete_original_pax_files=48705,
          full_original_pax_bytes=2692932527,distinct_original_files_semantically_joined=len(a.used),explicit_file_pin_comparisons=a.pin_checks,
          current_full_Owner_interpreter_reexecuted=False,current_native_or_Torch_executed=False,
          original_hosted_complete_native_and_pure_executions_joined=True,all_original_physical_PAX_bytes_previously_and_rolling_rechecked=True,
          original_all_parts_at_once_reader_reexecution_claimed=False,full_original35_qualified=False,full_pytorch_rewrite_complete=False,
          remaining14_direct_reference_diagnostics_native_qualification=False,elapsed_seconds=time.monotonic()-started)
        (out/"report.json").write_bytes(encoded(result));(out/"joined-original-members.json").write_bytes(encoded({n:a.rows[n] for n in sorted(a.used)}))
        (out/"source-IO-contract.json").write_bytes(encoded(source_proof))
        print(json.dumps({k:result[k] for k in ("status","core_stages","phase_stages","total_native_units","total_compile_link_processes","distinct_original_files_semantically_joined","explicit_file_pin_comparisons","elapsed_seconds")}))
    except BaseException as error:
        (out/"failure.json").write_bytes(encoded(dict(status="FAIL_READONLY_METADATA_JOIN_NOT_A_NATIVE_RERUN",traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,completed_sections=list(checks),originals_changed=False)))
        raise

if __name__=="__main__":
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root",required=True);parser.add_argument("--output",required=True)
    main(parser.parse_args())

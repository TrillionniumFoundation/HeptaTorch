#!/usr/bin/env python3
"""Prepare the exact 917d -> c24a42 -> ee60db full source chain inside the original preparation envelope."""
import argparse,ast,copy,hashlib,json,os,pathlib,resource,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
PREFIX="tools/current_runtime/current4483_empty_zero_strides_native_v1"
PACKAGE="runtime/current4483_empty_zero_strides_native_v1"
OLD_PACKAGE="runtime/current110_final_scalar_bulk_shared_v1"
POSITIVE="tools/current_runtime/current4483_empty_positive_strides_v1"
ZERO="tools/current_runtime/current4483_empty_zero_strides_v1"
OLD_PREPARE="tools/current_runtime/current110_final_scalar_bulk_shared_v1/PREPARE_FINAL_CI.py"
EXPECTED_PROFILE=dict(bytes=24432,sha256="aa10d68ab83cc72d5c46603ede83db0c602df839f9d7f92b603e7f33f0201ba7")
EXPECTED_MANIFEST=dict(bytes=12305,sha256="a604a69c2ce3936030a8455240527985744d423972727ae951039b7423561bbd")
EXPECTED_PROTOCOL=dict(bytes=10826,sha256="77babe27e7b2076fe800cd39be34144c445c9669ef42def939803243151a6051")
EXPECTED_DERIVATIONS=dict(bytes=10501,sha256="96850d525fab4de26c4bd2f1a5920d48a787004aa026783c0561622b113e7826")
EXPECTED_CHAIN=["917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2","c24a42acfaa059d30073dfe17d9342a3bf34867f5bbfd8e7c2c43bbe798211c8","ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2"]

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def git(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def parse(raw):
    def unique(pairs):
        out={}
        for key,value in pairs:
            need(key not in out,"duplicate JSON field");out[key]=value
        return out
    return json.loads(raw,object_pairs_hook=unique)

def version(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def read(path,expected=None):
    path=Path(path).absolute()
    need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary input path")
    with path.open("rb")as stream:
        before=os.fstat(stream.fileno());need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
        raw=stream.read();after=os.fstat(stream.fileno())
    need(version(before)==version(after)==version(path.stat())and len(raw)==before.st_size,"whole stable input")
    if expected:
        need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"whole pinned input "+str(path))
        if "git_blob_sha"in expected:need(git(raw)==expected["git_blob_sha"],"whole pinned Git body")
    return raw

def put(path,raw):
    path=Path(path).absolute()
    need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary output path")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(read(path)==raw,"whole created output")
    return dict(path=str(path),**pin(raw))

def safe(root,name):
    p=pathlib.PurePosixPath(name)
    need(name and str(p)==name and not p.is_absolute()and ".."not in p.parts,"canonical relative input")
    return root.joinpath(*p.parts)

def load_module(name,raw,path):
    ast.parse(raw,filename=str(path))
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def check_derivations(repo,plan,bind):
    need(len(plan["controllers"])==4,"all four exact original native controls")
    results=[]
    for row in plan["controllers"]:
        old=bind(row["original_path"],row["original"]).decode()
        candidate=bind(row["candidate_path"],row["candidate"]).decode()
        forward=old
        for edit in row["edits"]:
            need(forward.count(edit["old"])==edit["occurrences"],"exact old edit population")
            forward=forward.replace(edit["old"],edit["new"])
        need(forward==candidate,"whole derived controller equality")
        inverse=candidate
        for edit in reversed(row["edits"]):
            need(inverse.count(edit["new"])==edit["occurrences"],"exact inverse edit population")
            inverse=inverse.replace(edit["new"],edit["old"])
        need(inverse==old,"whole original controller restored")
        ast.parse(candidate)
        results.append(dict(name=row["name"],original=row["original"],candidate=row["candidate"],whole_forward_equal=True,whole_inverse_equal=True))
    row=plan["preparation_protocol"]
    raw=bind(row["original_path"],row["original"]).decode()
    start=raw.index(row["span_start"]);end=raw.index(row["span_end"],start)
    original=raw[start:end]
    need(pin(original.encode())==row["complete_original_span"],"complete original pipe protocol functions")
    need(len([n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)])==12,"all twelve original protocol functions")
    changed=original
    for edit in row["edits"]:
        need(changed.count(edit["old"])==edit["occurrences"],"exact resource specialization")
        changed=changed.replace(edit["old"],edit["new"])
    candidate=bind(row["candidate_path"],row["candidate"]).decode()
    need(candidate==row["header"]+changed,"whole specialized original protocol")
    inverse=changed
    for edit in reversed(row["edits"]):inverse=inverse.replace(edit["new"],edit["old"])
    need(inverse==original,"whole twelve-function inverse")
    before=parse(bind(plan["profile"]["original_path"],plan["profile"]["original"]))
    after=parse(bind(plan["profile"]["candidate_path"],plan["profile"]["candidate"]))
    need(set(before)==set(after)and set(before["files"])==set(after["files"])and len(after["files"])==110,"same complete source profile population")
    changed_paths=sorted(path for path in before["files"]if before["files"][path]!=after["files"][path])
    need(changed_paths==sorted(plan["profile"]["changed_source_members"])and len(changed_paths)==3,"exact three modified source members")
    for key in before:
        if key not in("name","files","source_derivation"):need(before[key]==after[key],"unchanged complete profile authority "+key)
    need(after["source_derivation"]["baseline_source_derivation"]==before["source_derivation"],"whole original derivation retained")
    need(after["source_derivation"]["runtime_chain"]==[dict(bytes=15674964,sha256=h)for h in EXPECTED_CHAIN],"exact explicit two-stage runtime chain")
    need(after["expected_native_sha256"]is None and after["source_origin_index"]is None and not after["runtime_qualified"]and not after["full_pytorch_rewrite_complete"],"no inherited native or runtime qualification")
    return dict(controllers=results,whole_protocol_inverse=True,profile_changed_source_members=changed_paths,
                unchanged_source_members=107,all14_limits_unchanged=True,new_numerical_stages_added=False)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original assertion-enabled execution")
    repo=args.repo.resolve();output=args.output.absolute()
    need(not output.exists()and repo not in output.parents and output not in repo.parents and output.name=="candidate-preparation","fresh isolated candidate preparation")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    def alarm(*_):raise TimeoutError("original aggregate preparation 180-second bound")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
    started=time.monotonic();output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.empty-zero-native.complete-preparation.v1",status="RUNNING",head=args.head,
        phases=[],native_executed=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,
        runtime_qualified=False,fresh65_qualified=False,full_PyTorch_rewrite_complete=False)
    protocol=None;reference=None;watched={};code=1
    try:
        need(len(args.head)==40 and all(c in"0123456789abcdef"for c in args.head),"fixed checkout head")
        need(subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"rev-parse","HEAD"],timeout=10).decode().strip()==args.head,"actual fixed checkout")
        def bind(name,expected=None):
            path=safe(repo,name);raw=read(path,expected)
            tracked=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"cat-file","blob",args.head+":"+name],timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
            need(tracked==raw,"complete same-head input "+name)
            row=dict(path=name,**pin(raw),git_blob_sha=git(raw),version=list(version(path.stat())))
            if name in watched:need(watched[name]==row,"same whole input version")
            watched[name]=row
            return raw
        bind(str(Path(__file__).resolve().relative_to(repo)))
        trigger=parse(bind(PREFIX+"/TRIGGER.json"))
        need(trigger["schema"]=="heptatorch.empty-zero-native.once-trigger.v1"and trigger["generation"]==1,"fixed single-generation trigger")
        need(trigger["candidate_runtime"]==dict(bytes=15674964,sha256=EXPECTED_CHAIN[-1]),"exact ee60 candidate")
        inputs=parse(bind(PREFIX+"/INPUTS.json",trigger["inputs"]))
        need(inputs["schema"]=="heptatorch.empty-zero-native.complete-inputs.v1"and inputs["files_count"]==len(inputs["files"]),"complete fixed input population")
        need(len({r["path"]for r in inputs["files"]})==len(inputs["files"]),"unique input paths")
        for row in inputs["files"]:bind(row["path"],row)
        plan=parse(bind(PREFIX+"/COMPLETE_CONTROLLER_DERIVATIONS.json",EXPECTED_DERIVATIONS))
        report["derivations"]=check_derivations(repo,plan,bind)
        protocol=load_module("_exact_preparation_protocol",bind(PREFIX+"/PREPARATION_PROTOCOL.py",EXPECTED_PROTOCOL),repo/PREFIX/"PREPARATION_PROTOCOL.py")
        reference=protocol.cgroup();protocol.check_resources(reference,reference,idle=True)
        report["resource_before"]=reference
        need(resource.getrlimit(resource.RLIMIT_CPU)==(120,120)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648),"original preparation CPU and address-space limits")
        unit=Path(reference["path"]).name.removesuffix(".service")
        names=("MemoryMax","RuntimeMaxUSec","Nice","KillMode","User","ControlGroup","ExecMainPID","CPUQuotaPerSecUSec","LimitCPU")
        command=["/usr/bin/systemctl","show",unit]+["--property="+n for n in names]
        observed=subprocess.run(command,capture_output=True,timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
        need(observed.returncode==0 and not observed.stderr,"actual preparation systemd properties")
        properties={}
        for line in observed.stdout.decode().splitlines():
            k,v=line.split("=",1);need(k in names and k not in properties,"unique exact service property");properties[k]=v
        need(set(properties)==set(names),"all actual preparation service properties")
        ci=load_module("_same_derived_ci",bind(PREFIX+"/CI.py"),repo/PREFIX/"CI.py")
        need(properties["MemoryMax"]=="2147483648"and ci.duration_seconds(properties["RuntimeMaxUSec"])==180 and properties["Nice"]=="19"
            and properties["KillMode"]=="control-group"and properties["ControlGroup"]==reference["unified_path"]
            and properties["ExecMainPID"]==str(os.getpid())and properties["CPUQuotaPerSecUSec"]=="infinity"and properties["LimitCPU"]=="120","exact original preparation service envelope")
        need(properties["User"]in(str(os.geteuid()),__import__("pwd").getpwuid(os.geteuid()).pw_name),"same actual preparation owner")
        report["systemd_properties"]=properties
        report["systemd_stdout"]=put(output/"SYSTEMD_PROPERTIES.stdout",observed.stdout)
        def phase(name,argv,cap):
            remaining=180-(time.monotonic()-started)
            need(remaining>0,"original aggregate preparation bound retained")
            protocol.run_phase(name,argv,min(cap,remaining),output,reference,report["phases"])
        baseline_output=output.parent/"preparation"
        need(not baseline_output.exists(),"fresh full original preparation")
        phase("original-complete113-preparation",[repo/OLD_PREPARE,"--repo",repo,"--head",args.head,"--output",baseline_output],180)
        baseline_report=parse(read(baseline_output/"REPORT.json"))
        need(baseline_report["status"]=="PASS_SAME_HEAD_FULL112_COMPOSITION_SCOPE_AND_ACTIVE113_NATIVE_BINDINGS"
            and baseline_report["all_dependencies_unchanged"]and baseline_report["installed_active_logical_files"]==113
            and not baseline_report["native_executed"],"whole original baseline source preparation completed")
        old_entry_path=repo/"tools/current_runtime/current110_final_scalar_bulk_shared_v1.py"
        old_entry=load_module("_fixed_original_entry",bind(str(old_entry_path.relative_to(repo))),old_entry_path)
        baseline=old_entry.load(repo/OLD_PACKAGE);baseline_check=old_entry.check(baseline)
        old_source=repo/OLD_PACKAGE/"source82/tools/current_runtime/source"
        need(pin(read(old_source/"runtime.hepta"))==dict(bytes=15674964,sha256=EXPECTED_CHAIN[0]),"fixed complete baseline runtime")
        before=repo/POSITIVE/"before/te_empty_contiguous.hepta"
        middle=repo/POSITIVE/"after/te_empty_contiguous.hepta"
        after=repo/ZERO/"candidate/te_empty_contiguous.hepta"
        builder=repo/OLD_PACKAGE/"tools/current_runtime/build.py"
        positive=output/"positive-source";zero=output/"zero-source"
        phase("apply-complete-positive-successor",[repo/POSITIVE/"controls/APPLY_CANDIDATE.py","--baseline-root",old_source,"--output",positive,
            "--builder",builder,"--before-function",before,"--after-function",middle],120)
        positive_report=parse(read(positive/"APPLICATION_REPORT.json"))
        need(positive_report["status"]=="PASS_COMPLETE_CANDIDATE_TREE_APPLIED_AND_ORIGINAL_BUILDER_RECHECKED"
            and positive_report["runtime_after"]==dict(bytes=15674964,sha256=EXPECTED_CHAIN[1])
            and positive_report["whole_runtime_and_unit_inverse"],"whole CP150 original source application")
        phase("apply-complete-zero-successor",[repo/ZERO/"controls/APPLY_ZERO_CANDIDATE.py","--baseline-root",positive,"--output",zero,
            "--builder",builder,"--before-function",middle,"--after-function",after],120)
        zero_report=parse(read(zero/"APPLICATION_REPORT.json"))
        need(zero_report["status"]=="PASS_COMPLETE_CANDIDATE_TREE_APPLIED_AND_ORIGINAL_BUILDER_RECHECKED"
            and zero_report["runtime_after"]==dict(bytes=15674964,sha256=EXPECTED_CHAIN[2])
            and zero_report["whole_runtime_and_unit_inverse"],"whole CP151 original source application")
        expected_manifest=bind(PREFIX+"/EXPECTED_MANIFEST.json",EXPECTED_MANIFEST)
        need(read(zero/"manifest.json",EXPECTED_MANIFEST)==expected_manifest,"exact complete successor manifest")
        profile_raw=bind(PACKAGE+"/PROFILE.json",EXPECTED_PROFILE);profile=parse(profile_raw)
        destination=repo/PACKAGE
        present={p.relative_to(destination).as_posix()for p in destination.rglob("*")if p.is_file()}
        need(present=={"PROFILE.json"},"fresh isolated profile-only package")
        changed=set(plan["profile"]["changed_source_members"])
        source_prefix="source82/tools/current_runtime/source/"
        all_rows=dict(profile["files"])
        for key in("builder","stack_inspector"):
            row=profile[key];need(row["path"]not in all_rows,"unique active helper");all_rows[row["path"]]={k:row[k]for k in("bytes","sha256")}
        need(len(all_rows)==112,"110 source plus two original active helpers")
        installed=[]
        for name,row in sorted(all_rows.items()):
            raw=read(zero/name[len(source_prefix):],row)if name in changed else baseline["data"][name]
            need(pin(raw)==row,"exact full successor package body")
            target=safe(destination,name);put(target,raw)
            alias=put(safe(output/"package",name),raw)
            installed.append(dict(path=name,**pin(raw),git_blob_sha=git(raw),retained_complete_body_path=alias["path"]))
        put(output/"package/PROFILE.json",profile_raw)
        new_entry_path=repo/PREFIX/"ENTRY.py"
        new_entry=load_module("_exact_new_entry",bind(PREFIX+"/ENTRY.py"),new_entry_path)
        active=new_entry.load(destination);checked=new_entry.check(active)
        need(checked["source_files"]==110 and checked["source"]["source_sha256"]==EXPECTED_CHAIN[-1],"new complete entry binds actual ee60 source")
        need(checked["original14_limits"]==baseline_check["original14_limits"]and len(checked["original14_limits"])==14,"all original14 exact limits")
        for key in("functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"):
            need(checked["source"][key]==baseline_check["source"][key],"whole source counts/ABI/DAG retained "+key)
        old_entry.recheck(baseline);new_entry.recheck(active)
        for name,row in watched.items():
            path=safe(repo,name);read(path,row);need(list(version(path.stat()))==row["version"],"every complete fixed input unchanged")
        final=protocol.cgroup();contract=protocol.check_resources(reference,final,idle=True)
        need(resource.getrlimit(resource.RLIMIT_CPU)==(120,120)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648),"original preparation process limits retained")
        need(time.monotonic()-started<180,"entire preparation fits original wall bound")
        binding=dict(schema="heptatorch.empty-zero-native.complete113-active-binding.v1",profile=EXPECTED_PROFILE,
            rows=installed,source_files=110,active_files=113,original14_limits=checked["original14_limits"],
            source_summary=checked["source"],source_runtime_chain=EXPECTED_CHAIN,all_bodies_fully_read=True,
            native_executed=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,runtime_qualified=False)
        report["complete_binding"]=put(output/"COMPLETE113_BINDINGS.json",enc(binding))
        report.update(status="PASS_ORIGINAL113_POSITIVE_ZERO_CHAIN_AND_NEW113_NATIVE_BINDINGS",
            original_preparation_report=pin(read(baseline_output/"REPORT.json")),positive_application_report=pin(read(positive/"APPLICATION_REPORT.json")),
            zero_application_report=pin(read(zero/"APPLICATION_REPORT.json")),runtime_chain=EXPECTED_CHAIN,
            profile=EXPECTED_PROFILE,manifest=EXPECTED_MANIFEST,source_check=checked,installed_package=str(destination),
            complete_source_files=110,complete_active_files=113,all_same_head_inputs_unchanged=True,
            resource_after=final,final_resource_check=contract,original_four_native_stages_ready=True,
            no_native_qualification_inherited=True,Owner_fusion_candidate_included=False)
        code=0
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_EMPTY_ZERO_NATIVE_PREPARATION",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        if protocol is not None and reference is not None:
            try:
                final=protocol.cgroup();report["resource_after"]=final
                report["final_resource_check"]=protocol.check_resources(reference,final,idle=True)
            except BaseException as error:
                code=1;report["status"]="FAIL_COMPLETE_EMPTY_ZERO_NATIVE_PREPARATION"
                report["resource_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        report["elapsed_seconds"]=time.monotonic()-started
        if report["elapsed_seconds"]>=180:code=1;report["status"]="FAIL_COMPLETE_EMPTY_ZERO_NATIVE_PREPARATION";report["wall_bound_exceeded"]=True
        report["complete_same_head_inputs"]=list(watched.values())
        put(output/"REPORT.json",enc(report));signal.alarm(0)
        print(json.dumps(dict(status=report["status"],report=pin(read(output/"REPORT.json")),elapsed_seconds=report["elapsed_seconds"],native_executed=False)),flush=True)
    return code

if __name__=="__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Actual source-only diagnostic of the explicit empty-stride chain; never a native or cgroup admission."""
import argparse,ast,copy,hashlib,json,os,signal,stat,subprocess,sys,time,types,zipfile
from pathlib import Path
PREFIX="tools/current_runtime/current4483_empty_sgd_zero_strides_native_v1"
PACKAGE="runtime/current4483_empty_sgd_zero_strides_native_v1"
OLD_PACKAGE="runtime/current110_final_scalar_bulk_shared_v1"
EXPECTED_PREPARE=dict(bytes=24511,sha256="3953805e948eaa336e2155a489c56cc9019fbd5ea1a42b83baed1a1830cfaf5a")
EXPECTED_ZIP=dict(bytes=94789383,sha256="6ad67ba2318cd03621ad60c2441729a3b5a33f72dc178d86908856481b85f117")
ZIP_PREFIX="prepared/official/preparation/composition/package/"
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def load(name,raw,path):
    ast.parse(raw,filename=str(path));module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--artifact",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args();repo=args.repo.resolve();output=args.output.absolute()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled source diagnostic")
    need(not output.exists(),"fresh diagnostic output");output.mkdir(parents=True)
    started=time.monotonic()
    def alarm(*_):raise TimeoutError("bounded source diagnostic")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
    rows=[]
    def bind(name,expected=None):
        path=repo/name;raw=path.read_bytes()
        if expected:
            need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"whole fixture pin "+name)
            if "git_blob_sha"in expected:need(git(raw)==expected["git_blob_sha"],"whole fixture Git identity")
        rows.append(dict(path=name,**pin(raw),git_blob_sha=git(raw)))
        return raw
    prep_path=repo/PREFIX/"PREPARE.py";prep=load("_exact_empty_native_preparation",bind(PREFIX+"/PREPARE.py",EXPECTED_PREPARE),prep_path)
    plan=prep.parse(bind(PREFIX+"/COMPLETE_CONTROLLER_DERIVATIONS.json",prep.EXPECTED_DERIVATIONS))
    relation=prep.check_derivations(repo,plan,bind)
    extension=prep.check_preparation_extension(repo,prep.parse(bind(PREFIX+"/COMPLETE_PREPARATION_EXTENSION.json")),bind)
    ast_rows=[]
    for path in sorted(repo.rglob("*.py")):
        raw=prep.read(path);ast.parse(raw,filename=str(path));ast_rows.append(dict(path=path.relative_to(repo).as_posix(),**pin(raw),git_blob_sha=git(raw)))
    rejection_rows=[]
    def rejected(name,changed_plan=None,changed_path=None,changed_bytes=None):
        def altered(path,expected=None):
            raw=bind(path,expected)
            return changed_bytes if path==changed_path else raw
        try:prep.check_derivations(repo,changed_plan if changed_plan is not None else plan,altered)
        except (AssertionError,ValueError) as error:
            rejection_rows.append(dict(name=name,rejected=True,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("control mutation accepted: "+name)
    bad=copy.deepcopy(plan);bad["controllers"]=bad["controllers"][:-1];rejected("omit-one-original-controller",changed_plan=bad)
    bad=copy.deepcopy(plan);bad["controllers"][-1]["edits"][0]["occurrences"]+=1;rejected("wrong-complete-occurrence-population",changed_plan=bad)
    ci_path=PREFIX+"/CI.py";ci_raw=bind(ci_path)
    need(ci_raw.count(b"def main(")==1,"one complete CI entry")
    rejected("unauthorized-computational-change",changed_path=ci_path,changed_bytes=ci_raw.replace(b"def main(",b"def unauthorized_main("))
    profile_path=PACKAGE+"/PROFILE.json";new_profile=prep.parse(bind(profile_path,prep.EXPECTED_PROFILE))
    bad=copy.deepcopy(new_profile);bad["original14_limits"]["source_bytes"]+=1
    rejected("enlarged-original-source-budget",changed_path=profile_path,changed_bytes=prep.enc(bad))
    bad=copy.deepcopy(new_profile);bad["source_derivation"]["runtime_chain"][1]["sha256"]="0"*64
    rejected("missing-positive-intermediate-identity",changed_path=profile_path,changed_bytes=prep.enc(bad))
    bad=copy.deepcopy(new_profile);bad["runtime_qualified"]=True
    rejected("inherited-runtime-qualification",changed_path=profile_path,changed_bytes=prep.enc(bad))
    artifact=args.artifact.absolute()
    with artifact.open("rb")as stream:
        before=os.fstat(stream.fileno());digest=hashlib.sha256();count=0
        while True:
            block=stream.read(1048576)
            if not block:break
            count+=len(block);digest.update(block)
        after=os.fstat(stream.fileno())
    need(prep.version(before)==prep.version(after)==prep.version(artifact.stat()),"stable whole audited artifact")
    need(dict(bytes=count,sha256=digest.hexdigest())==EXPECTED_ZIP,"exact prior audited original artifact carrier")
    old_profile=prep.parse(bind(OLD_PACKAGE+"/PROFILE.json",plan["profile"]["original"]))
    source_rows=dict(old_profile["files"])
    for key in("builder","stack_inspector"):
        row=old_profile[key];source_rows[row["path"]]={k:row[k]for k in("bytes","sha256")}
    need(len(source_rows)==112,"whole baseline active112 plus fixed profile")
    restored=[]
    with zipfile.ZipFile(artifact)as archive:
        names=archive.namelist();need(len(set(names))==len(names),"unique ZIP paths")
        for name,expected in sorted(source_rows.items()):
            member=ZIP_PREFIX+name
            if name==old_profile["stack_inspector"]["path"]:member="prepared/unit-inputs/inspect_stack.py"
            info=archive.getinfo(member);need(not info.is_dir()and info.file_size==expected["bytes"],"complete expected original source member")
            with archive.open(info)as stream:
                raw=stream.read();need(stream.read(1)==b"","actual member EOF")
            need(pin(raw)==expected,"complete original source body pin")
            prep.put(repo/OLD_PACKAGE/name,raw)
            restored.append(dict(path=name,artifact_member=member,**pin(raw),git_blob_sha=git(raw),crc32=info.CRC))
    need(prep.version(artifact.stat())==prep.version(before),"whole original artifact unchanged")
    old_entry_path=repo/"tools/current_runtime/current110_final_scalar_bulk_shared_v1.py"
    old_entry=load("_exact_original_entry",bind(old_entry_path.relative_to(repo).as_posix(),plan["controllers"][0]["original"]),old_entry_path)
    baseline=old_entry.load(repo/OLD_PACKAGE);baseline_check=old_entry.check(baseline)
    source=repo/OLD_PACKAGE/"source82/tools/current_runtime/source";builder=repo/OLD_PACKAGE/old_profile["builder"]["path"]
    positive_root=repo/"tools/current_runtime/current4483_empty_positive_strides_v1"
    zero_root=repo/"tools/current_runtime/current4483_empty_zero_strides_v1"
    sgd_root=repo/"tools/current_runtime/sgd_empty_zero_stride_public_v1/package-propagation-v1"
    phases=[]
    def application(name,controller,baseline_root,target,before,after,expected_runtime):
        argv=[sys.executable,"-I","-S","-B",str(controller),"--baseline-root",str(baseline_root),"--output",str(target),
              "--builder",str(builder),"--before-function",str(before),"--after-function",str(after)]
        t=time.monotonic();completed=subprocess.run(argv,cwd=output,env={"PATH":"/usr/bin:/bin"},stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
        phase=dict(name=name,argv=argv,returncode=completed.returncode,stdout=prep.put(output/(name+".stdout"),completed.stdout),
             stderr=prep.put(output/(name+".stderr"),completed.stderr),elapsed_seconds=time.monotonic()-t,
             subprocess_communicate_returned=True,stdout_EOF=True,stderr_EOF=True,cgroup_qualified=False,native_executed=False)
        phases.append(phase);need(completed.returncode==0 and completed.stderr==b"","original complete source application succeeded")
        report=prep.parse(prep.read(target/"APPLICATION_REPORT.json"))
        need(report["status"]=="PASS_COMPLETE_CANDIDATE_TREE_APPLIED_AND_ORIGINAL_BUILDER_RECHECKED"
             and report["whole_runtime_and_unit_inverse"]
             and report["runtime_after"]==dict(bytes=15674964,sha256=expected_runtime),"original complete source application relation")
        phase["application_report"]=pin(prep.read(target/"APPLICATION_REPORT.json"))
        return report
    positive=output/"positive-source";zero=output/"zero-source"
    p=application("positive",positive_root/"controls/APPLY_CANDIDATE.py",source,positive,
         positive_root/"before/te_empty_contiguous.hepta",positive_root/"after/te_empty_contiguous.hepta",prep.EXPECTED_CHAIN[1])
    z=application("zero",zero_root/"controls/APPLY_ZERO_CANDIDATE.py",positive,zero,
         positive_root/"after/te_empty_contiguous.hepta",zero_root/"candidate/te_empty_contiguous.hepta",prep.EXPECTED_CHAIN[2])
    sgd=output/"sgd-source"
    g=application("sgd",sgd_root/"candidate/APPLY_SGD_ZERO_CANDIDATE.py",zero,sgd,
         sgd_root/"before/tb221_contiguous.hepta",sgd_root/"after/tb221_contiguous.hepta",prep.EXPECTED_CHAIN[3])
    need(prep.read(sgd/"manifest.json",prep.EXPECTED_MANIFEST)==bind(PREFIX+"/EXPECTED_MANIFEST.json",prep.EXPECTED_MANIFEST),"complete final manifest")
    new_rows=dict(new_profile["files"])
    for key in("builder","stack_inspector"):
        row=new_profile[key];new_rows[row["path"]]={k:row[k]for k in("bytes","sha256")}
    changed=set(plan["profile"]["changed_source_members"]);source_prefix="source82/tools/current_runtime/source/"
    installed=[]
    for name,expected in sorted(new_rows.items()):
        raw=prep.read(sgd/name[len(source_prefix):],expected)if name in changed else baseline["data"][name]
        need(pin(raw)==expected,"complete final native package source identity")
        prep.put(repo/PACKAGE/name,raw);installed.append(dict(path=name,**pin(raw),git_blob_sha=git(raw)))
    new_entry_path=repo/PREFIX/"ENTRY.py"
    new_entry=load("_complete_new_native_entry",bind(PREFIX+"/ENTRY.py",plan["controllers"][0]["candidate"]),new_entry_path)
    current=new_entry.load(repo/PACKAGE);checked=new_entry.check(current);new_entry.recheck(current);old_entry.recheck(baseline)
    need(checked["source_files"]==110 and checked["source"]["source_sha256"]==prep.EXPECTED_CHAIN[3],"full113 source identity")
    need(checked["original14_limits"]==baseline_check["original14_limits"]and len(checked["original14_limits"])==14,"original14 source limits")
    for key in("functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"):
        need(checked["source"][key]==baseline_check["source"][key],"complete counts ABI DAG "+key)
    middle_entry_path=repo/"tools/current_runtime/current4483_empty_zero_strides_native_v1/ENTRY.py"
    middle_entry=load("_fixed_ee60_entry",bind(middle_entry_path.relative_to(repo).as_posix(),dict(bytes=11421,sha256="9f1cd7a2e1701aef49383beed8da0cf07d2cfb2ee635d46c47ba38757a3ff8b3")),middle_entry_path)
    cross_profiles=[]
    for label,checker,profile_body in(
        ("ee60-entry-sgd-profile",middle_entry,bind(PACKAGE+"/PROFILE.json",prep.EXPECTED_PROFILE)),
        ("sgd-entry-ee60-profile",new_entry,bind(plan["profile"]["intermediate_path"],plan["profile"]["intermediate"]))):
        target=output/"profile-refusals"/label
        prep.put(target/"PROFILE.json",profile_body)
        try:checker.load(target)
        except ValueError as error:
            need(str(error)=="regular file with exact size required: "+str(target/"PROFILE.json"),"actual wrong-profile boundary is first size check")
            cross_profiles.append(dict(name=label,rejected=True,error_type=type(error).__name__,error=str(error),complete_wrong_profile=pin(profile_body)))
        else:raise AssertionError("cross-profile accepted "+label)
    need(prep.version(artifact.stat())==prep.version(before),"artifact stable after all checks")
    report=dict(schema="heptatorch.empty-sgd-zero-native.actual-source-preflight.v1",
        status="PASS_COMPLETE_ORIGINAL113_THREE_APPLICATIONS_AND_SGD113_SOURCE_ONLY",
        artifact=EXPECTED_ZIP,artifact_complete_sha256_checked=True,artifact_version=list(prep.version(before)),
        elapsed_seconds=time.monotonic()-started,python=sys.version,platform=sys.platform,controller=pin(Path(__file__).read_bytes()),
        fixture_root=str(repo),fixed_inputs=rows,ast=ast_rows,complete_derivations=relation,complete_preparation_extension=extension,rejection_controls=rejection_rows,cross_profile_refusals=cross_profiles,
        original113_members=restored,applications=phases,source_runtime_chain=prep.EXPECTED_CHAIN,
        candidate113_members=installed,original_source_check=baseline_check,candidate_source_check=checked,
        all64_original_source_checks_pass=True,all14_original_limits_retained=True,complete_ABI_and_module_DAG_retained=True,
        original_application_controllers_unmodified=True,model_executed=False,native_executed=False,
        cgroup_qualification_claimed=False,CPU_or_memory_enforcement_qualification_claimed=False,
        full_SOURCE_admission=False,Core_gate_grant_issued=False,runtime_qualified=False,fresh65_qualified=False,
        note="Actual source-only diagnostic on the primary executor. Existing artifact transports source bytes only; previous native success is not inherited. Original Linux resource admission is reserved for the new one-shot workflow.")
    prep.put(output/"REPORT.json",prep.enc(report));signal.alarm(0)
    print(json.dumps(dict(status=report["status"],report=pin(prep.read(output/"REPORT.json")),elapsed_seconds=report["elapsed_seconds"],
        original_source_files=len(restored)+1,candidate_source_files=len(installed)+1,source_counts=checked["source"],native_executed=False),sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())

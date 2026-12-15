#!/usr/bin/env python3
"""Run all original131 cases and full pure readback under private Torch custody."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ENVIRONMENT="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"

def need(value,message):
    if not value:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path):
    path=Path(path);before=path.lstat()
    need(path.resolve(strict=True)==path.absolute() and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,"ordinary canonical single-link input")
    raw=path.read_bytes();after=path.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before)==fields(after),"stable full input bytes")
    return raw

def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))

def load(path,name,expected=None):
    path=Path(path);raw=read(path)
    need(expected is None or sha(raw)==expected,"whole fixed executable Python source")
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(read(path)==raw,"loaded source unchanged")
    return module

def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")

def source_census(root):
    raw=read(root/"source-lock.json");manifest=json.loads(raw)
    need(manifest["schema"]=="heptatorch.common2019.generator131.executed-source-stage.v1",
         "complete immutable stage schema")
    files={str(p.relative_to(root)):identity(p) for p in root.rglob("*")
           if p.is_file() and p!=root/"source-lock.json"}
    need(files==manifest["files"],"all and only exact entire staged source/fixture files")
    return dict(manifest=identity(root/"source-lock.json"),files=files)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("source-root","build","prefix","copied-manifest","stack-build","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated assertion-enabled host coordinator")
    root,build,prefix,manifest,stack=[p.resolve(strict=True) for p in
        (args.source_root,args.build,args.prefix,args.copied_manifest,args.stack_build)]
    repo=root/"repository";package=root/"qualifier2019-v1";tool=root/"abi32-pair"
    out=args.output.absolute()
    need(not out.exists() and all(not out.is_relative_to(p) and not p.is_relative_to(out)
         for p in (root,build,prefix,stack)),"fresh output separate from every input")
    out.parent.mkdir(parents=True,exist_ok=True)
    need(shutil.disk_usage(out.parent).free>=20*(1<<30) and shutil.disk_usage("/").free>=1<<30,
         "at least20GiB output and1GiB system free before complete original131")
    out.mkdir()
    sys.path.insert(0,str(repo/"tests"))
    from common2019_generator131_v1 import derive
    sources_before=source_census(root)
    source_proof=derive.verify_qualifier(package)
    process=load(repo/"tests/current_runtime_process.py","generator131_frozen_process_supervisor",SUPERVISOR)
    verifier=repo/"tests/rankn_float_copysign_v1/reference_environment.py"
    need(sha(read(verifier))==ENVIRONMENT,"whole original installation custodian")
    manifest_before=identity(manifest)
    build_sha=sha(read(build/"build.json"));tool_sha=sha(read(tool/"build.json"))
    need(sha(read(build/"heptatorch"))==IMAGE and sha(read(build/"runtime.hepta"))==SOURCE,
         "only actual qualified2019 subject")
    processes=[]
    report=dict(schema="heptatorch.common2019.generator131.complete.v1",status="RUNNING",
        source_sha256=SOURCE,native_sha256=IMAGE,processes=processes,source_before=sources_before,
        source_derivation=source_proof,copied_manifest=manifest_before,native_qualified=False,
        independent_CI_qualified=False,full_pytorch_rewrite_complete=False)
    def stage(label,argv,timeout=900,allow_failed=False):
        destination=out/"processes"/label;destination.mkdir(parents=True)
        receipt=process.execute(argv,destination,timeout,cwd=repo)
        processes.append(dict(stage=label,receipt=str(destination/"runner.json"),argv=argv,
                              stdout=identity(destination/"runner.stdout"),stderr=identity(destination/"runner.stderr")))
        save(out/"report.json",report)
        need(receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt.get("execution_error")
             and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
             and not receipt["running_descendants_after_cleanup"],"complete clean process tree and streams: "+label)
        if not allow_failed:
            need(receipt["exit_code"]==0 and read(destination/"runner.stderr")==b"",
                 "actual child exit0 and empty stderr: "+label)
        return receipt
    command=["/usr/bin/env","ATEN_CPU_CAPABILITY=avx2","OMP_NUM_THREADS=1",
             "MKL_NUM_THREADS=1","OPENBLAS_NUM_THREADS=1",str(prefix/"bin/python3.12"),"-I","-B"]
    def installation(label):
        destination=out/(label+".json")
        stage(label,command+[str(verifier),"--prefix",str(prefix),"--wheel",
            str(prefix/"pytorch-reference-wheel.whl"),"--copied-manifest",str(manifest),"--output",str(destination)])
        result=json.loads(read(destination))
        need(result["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
             and result["wheel_members"]==12567 and result["installation_files"]==17482,
             "all12567 fixed wheel members and17482 installed files")
        return result
    try:
        with (prefix/"strict-oracle.lock").open("r+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=installation("installation-before")
            code=("import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
                  "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
                  "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
                  "assert all(pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); print(sys.version)")
            stage("private-interpreter",command+["-c",code,str(prefix)])
            native_args=[str(HERE/"worker.py"),"--package",str(package),"--private-prefix",str(prefix),
                "--repository",str(repo),"--candidate",str(root/"candidate712"),"--build-directory",str(build),
                "--tool-build",str(tool),"--stack-build",str(stack),"--original-package-root",str(root/"original26"),
                "--expected-native-sha256",IMAGE,"--expected-build-sha256",build_sha,
                "--expected-tool-build-sha256",tool_sha,"--output",str(out/"native-original131")]
            child=stage("original131",command+native_args,timeout=10800,allow_failed=True)
            after=installation("installation-after")
            need(before==after and identity(manifest)==manifest_before,"complete private installation unchanged")
            report["private_custody"]=dict(prefix=str(prefix),before=identity(out/"installation-before.json"),
                after=identity(out/"installation-after.json"),wheel_members=12567,installation_files=17482,
                full_before_after_equal=True,all_interpreter_paths_private=True)
            need(child["exit_code"]==0 and read(out/"processes/original131/runner.stderr")==b"",
                 "all original131 native cases must actually pass with empty stderr")
        raw_report=json.loads(read(out/"native-original131/report.json"))
        need(raw_report["status"]=="PASS_CURRENT2019_GENERATOR131" and raw_report["cases"]==131,
             "exact actual complete original131 report")
        pure=load(package/"original_reader.py","generator131_original_complete_pure_reader")
        admission=load(package/"admission.py","generator131_current_admission_for_pure")
        inputs=admission.Inputs()
        counts=pure.qualify_generator131(raw_report,repo,build,build_sha,out/"native-original131",package,
            root/"candidate712",root/"original26",tool,stack,inputs)
        # Every original full Owner/raw predicate ran above. These additional
        # source-domain assertions consume the same complete Tensor observations.
        helper=load(repo/"tests/common2019_sum_f32_v1/source_binding.py",
                    "generator131_complete_observed_tensor_source_domain",
                    "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a")
        domains=[]
        for group in ("oracle24","native11","entry59","dispatch"):
            for child_record in raw_report["groups"][group]["native_children"]:
                for frame in child_record["frames"]:
                    for phase in ("owner_before","owner_after"):
                        row=frame[phase]
                        if row["family"]=="tensor":
                            snapshot=json.loads(pure.payload(out/"native-original131"/group/"native",
                                                             row["decoded"],inputs,compressed=True))
                            domains.append(helper.verify_observed_domain(snapshot))
        need(domains and all(d["original_full_owner_read_retained"] and not d["original_snapshot_mutated"]
             for d in domains),"every complete actual Tensor Owner satisfies original-path source obligations")
        unchanged=inputs.unchanged()
        need(unchanged and all(unchanged.values()),"all pure source and raw evidence unchanged")
        save(out/"pure-readback.json",dict(status="PASS_COMPLETE_ORIGINAL131_PURE_READBACK",
            counts=counts,observed_tensor_domains=domains,inputs=inputs.rows,after=unchanged,
            native_executed=False,all_original_case_and_Owner_predicates_preserved=True))
        report["source_after"]=source_census(root)
        need(report["source_after"]==sources_before,"every entire immutable staged source unchanged")
        report.update(status="PASS_COMMON2019_ORIGINAL_GENERATOR131",native_qualified=True,
            counts=counts,original_case_groups=dict(oracle24=24,native11=11,entry59=59,dispatch=37),
            native_report=identity(out/"native-original131/report.json"),
            pure_report=identity(out/"pure-readback.json"),tensor_domain_observations=len(domains),
            original_failures_and_historical_records_preserved=True)
    except BaseException:
        report.update(status="FAIL",error=traceback.format_exc());save(out/"report.json",report);raise
    save(out/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","counts","tensor_domain_observations",
        "native_qualified","independent_CI_qualified")},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())

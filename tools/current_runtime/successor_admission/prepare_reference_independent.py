#!/usr/bin/env python3
"""Use both unchanged reference preparers while retaining independent file copies."""
from pathlib import Path
import argparse, fcntl, hashlib, json, os, stat, sys, time, traceback, types
HERE=Path(__file__).resolve().parent
CUSTODY="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
PREPARER="4142a0e5394c0d4004d19e173dd46b4732c8e4d634f42d390b66bcc5808e2a32"
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ANCHOR="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
WHEEL="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
INSTALLED="build/pytorch-reference-installed"
def need(value,message):
    if not value:raise ValueError("independent original reference preparation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def identity(path):
    path=Path(path).absolute();before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,
         "independent ordinary file: "+str(path))
    h=hashlib.sha256();size=0
    with path.open("rb")as stream:
        while block:=stream.read(1<<20):h.update(block);size+=len(block)
    after=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    need(all(getattr(before,k)==getattr(after,k)for k in fields) and size==after.st_size,
         "stable complete original read")
    return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(after.st_mode),
                physical={k:getattr(after,k)for k in fields})
def load(path,raw,name):
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
def clean(r):
    return (r.get("started") is True and r.get("exit_code")==0
        and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True and r.get("stderr_bytes")==0
        and not r.get("timed_out") and not r.get("forced_cleanup") and not r.get("cleanup_errors")
        and not r.get("running_descendants_after_cleanup") and not r.get("execution_error"))
def preparation_observations(stages):
    receipts=[row.get("receipt")for row in stages]
    unresolved=sum(not isinstance(r,dict) or type(r.get("started"))is not bool for r in receipts)
    known=[r for r in receipts if isinstance(r,dict) and type(r.get("started"))is bool]
    return dict(preparation_attempts=len(stages),unresolved_preparation_attempts=unresolved,
                actual_preparation_processes=None if unresolved else sum(r["started"] for r in known),
                successful_preparation_processes=sum(clean(r) for r in known))
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--source-repository",type=Path,required=True)
    parser.add_argument("--candidate",type=Path,required=True)
    parser.add_argument("--torch-python",type=Path,required=True)
    parser.add_argument("--oracle-lock",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B orchestration")
    source=args.source_repository.resolve(strict=True);candidate=args.candidate.resolve(strict=True)
    need(source!=candidate and not source.is_relative_to(candidate) and not candidate.is_relative_to(source),
         "separate source and candidate trees")
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists()
         and not output.is_relative_to(source) and not output.is_relative_to(candidate),
         "fresh independent evidence directory")
    output.mkdir(parents=True)
    inputs={}
    def bind(path,expected=None):
        path=Path(path).absolute();row=identity(path)
        if expected is not None:need(row["sha256"]==expected,"exact complete original input")
        key=str(path);need(key not in inputs or inputs[key]==row,"bound original physical identity unchanged")
        inputs[key]=row
        raw=path.read_bytes()
        need(len(raw)==row["bytes"] and sha(raw)==row["sha256"]
             and all(getattr(path.lstat(),k)==value for k,value in row["physical"].items()),
             "full returned source bytes retain the bound physical identity")
        return raw
    custody_path=source/"tests/pinned_reference_custody.py"
    custody_raw=bind(custody_path,CUSTODY)
    need(bind(candidate/"tests/pinned_reference_custody.py",CUSTODY)==custody_raw,"unchanged custodian in both trees")
    prepare_path=HERE/"prepare_reference.py";bind(prepare_path,PREPARER)
    supervisor_path=source/"tests/current_runtime_process.py"
    supervisor_raw=bind(supervisor_path,SUPERVISOR)
    supervisor=load(supervisor_path,supervisor_raw,"independent_reference_original_supervisor")
    anchor_raw=bind(candidate/"compatibility/pytorch-official-wheel-members.json",ANCHOR)
    need(bind(source/"compatibility/pytorch-official-wheel-members.json",ANCHOR)==anchor_raw,"same complete independent wheel anchor")
    anchor=json.loads(anchor_raw)
    need(anchor["member_count"]==13337 and anchor["file_count"]==12568
         and anchor["directory_count"]==769 and anchor["wheel"]["sha256"]==WHEEL,"whole official wheel census")
    original_record=anchor["captured_core_members"]["original-wheel-RECORD"]
    members={n:r for n,r in anchor["members"].items()if r["kind"]=="file" and n!=original_record}
    need(len(members)==12567 and sum(r["bytes"]for r in members.values())==751277549,
         "complete original immutable population")
    wheel_entities=[]
    for root in (source,candidate):
        path=root/"build/pytorch-reference-wheel.whl";record=identity(path)
        need(record["bytes"]==209530490 and record["sha256"]==WHEEL,"already complete independent official wheel")
        inputs[str(path)]=record
        wheel_entities.append((record["physical"]["st_dev"],record["physical"]["st_ino"]))
        need(not (root/INSTALLED).exists(),"both original snapshot destinations are fresh")
    need(len(set(wheel_entities))==2,"independent original source and candidate wheel entities")
    for name in ("pytorch-install.json","pytorch-reference-support-install.json"):
        bind(source/"build"/name)
    bind(args.torch_python.resolve(strict=True));bind(Path(__file__).resolve())
    stages=[];started=time.monotonic();failed=False
    report=dict(schema="heptatorch.successor.independent-reference-preparation.v1",status="RUNNING",
        source_repository=str(source),candidate=str(candidate),original_custodian_sha256=CUSTODY,
        original_preparer_sha256=PREPARER,original_supervisor_sha256=SUPERVISOR,
        **preparation_observations(stages),Torch_executed=False,native_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,stages=stages)
    def stage(name,command):
        directory=output/name;directory.mkdir()
        save(directory/"request.json",dict(argv=command,cwd=str(source),timeout_seconds=900))
        print(json.dumps(dict(stage=name,state="starting")),flush=True)
        receipt=None;observation_error=None
        try:
            receipt=supervisor.execute(command,directory,900,cwd=source,mirror_stderr=False)
        finally:
            if receipt is None:
                try:
                    receipt=json.loads((directory/"runner.json").read_bytes())
                    need(isinstance(receipt,dict),"original exception receipt is an object")
                except BaseException as error:
                    receipt=None;observation_error=repr(error)
            stages.append(dict(name=name,receipt=receipt,process_directory=str(directory),
                               observation_error=observation_error))
            report.update(preparation_observations(stages))
            save(output/"report.json",report)
        need(isinstance(receipt,dict) and clean(receipt),"complete original preparation process: "+name)
        for channel in ("stdout","stderr"):
            data=(directory/("runner."+channel)).read_bytes()
            need(len(data)==receipt[channel+"_bytes"] and sha(data)==receipt[channel+"_sha256"],
                 "complete original preparation stream")
        need(json.loads((directory/"runner.json").read_bytes())==receipt,"unchanged original supervisor receipt")
        return json.loads((directory/"runner.stdout").read_bytes())
    try:
        save(output/"report.json",report)
        with args.oracle_lock.open("a+b")as lock:
            fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
            first=stage("independent-candidate-original-custody",[
                str(args.torch_python.absolute()),"-I","-B",str(candidate/"tests/pinned_reference_custody.py"),
                "--prepare-installed","--repository",str(candidate)])
        need(first["schema"]=="heptatorch.pinned-reference.shared-installed-preparation.v1"
             and first["official_wheel_sha256"]==WHEEL and first["official_member_anchor_sha256"]==ANCHOR
             and first["installed_members"]==12567 and first["installed_bytes"]==751277549
             and first["Torch_executed"] is False and first["native_executed"] is False,
             "complete first original preparation without a shared pool")
        stage("unchanged-original-reference-preparer",[
            str(args.torch_python.absolute()),"-I","-B",str(prepare_path),
            "--source-repository",str(source),"--candidate",str(candidate),
            "--oracle-lock",str(args.oracle_lock.absolute()),"--output",str(output/"original-preparation.json")])
        original=json.loads((output/"original-preparation.json").read_bytes())
        proof=original["original_prepare_installed"]
        need(original["status"]=="PREPARED_ALL_FIXED_REFERENCE_INPUTS_ONLY"
             and original["source_repository"]==str(source) and original["candidate"]==str(candidate)
             and original["custody_sha256"]==CUSTODY and original["shared_snapshot_pool"]==str(source/INSTALLED)
             and proof["official_wheel_sha256"]==WHEEL and proof["official_member_anchor_sha256"]==ANCHOR
             and proof["installed_members"]==12567 and proof["installed_bytes"]==751277549
             and original["Torch_executed"] is False and original["native_executed"] is False,
             "complete unchanged second original preparation")
        independent={}
        for root in (source,candidate):
            paths=list((root/INSTALLED).rglob("*"))
            need(not any(p.is_symlink()for p in paths)
                 and {p.relative_to(root/INSTALLED).as_posix()for p in paths if p.is_file()}==set(members),
                 "complete exact snapshot namespace")
        for name,expected in members.items():
            a=identity(source/INSTALLED/name);b=identity(candidate/INSTALLED/name)
            wanted=dict(bytes=expected["bytes"],sha256=expected["sha256"],mode=expected["mode"]&~0o022)
            need({k:a[k]for k in wanted}==wanted=={k:b[k]for k in wanted},"both complete original immutable copies")
            pa,pb=a["physical"],b["physical"]
            need((pa["st_dev"],pa["st_ino"])!=(pb["st_dev"],pb["st_ino"]),"distinct physical snapshot entities")
            independent[name]=dict(source=a,candidate=b)
        for name,rows in independent.items():
            for role,root in (("source",source),("candidate",candidate)):
                path=root/INSTALLED/name;now=path.lstat()
                need(not path.is_symlink() and all(getattr(now,k)==v for k,v in rows[role]["physical"].items()),
                     "every complete snapshot identity survives the whole readback")
        for name in ("pytorch-install.json","pytorch-reference-support-install.json"):
            need(identity(source/"build"/name)["sha256"]==identity(candidate/"build"/name)["sha256"],
                 "unchanged complete actual installation report roles")
        need(not any(n=="torch" or n.startswith("torch.")for n in sys.modules),"preparation imports no Torch")
        for path,record in inputs.items():need(identity(path)==record,"every original input remains physically unchanged")
        save(output/"snapshot-independence.json",dict(installed_members=12567,bytes_per_copy=751277549,
            every_link_count_one=True,every_source_candidate_inode_distinct=True,files=independent))
        report.update(status="PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS",
            installed_members_per_copy=12567,installed_bytes_per_copy=751277549,
            all_snapshot_link_counts_one=True,all_snapshot_inodes_distinct=True,all_inputs_unchanged=True,
            snapshot_independence_sha256=sha((output/"snapshot-independence.json").read_bytes()))
    except BaseException:
        failed=True;report.update(status="FAIL_INDEPENDENT_ORIGINAL_REFERENCE_PREPARATION",error=traceback.format_exc())
    finally:
        report.update(stages=stages,inputs=inputs,elapsed_seconds=time.monotonic()-started)
        save(output/"report.json",report)
        print(json.dumps(dict(status=report["status"],**preparation_observations(stages),
                             numerical_qualification_transferred=False)),flush=True)
    return 1 if failed else 0
if __name__=="__main__":raise SystemExit(main())

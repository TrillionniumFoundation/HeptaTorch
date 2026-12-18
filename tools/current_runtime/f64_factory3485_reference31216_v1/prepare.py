#!/usr/bin/env python3
"""Prepare complete independent original reference installations on exact 3.12.16."""
from pathlib import Path, PurePosixPath
import argparse, base64, gzip, hashlib, json, lzma, os, shutil, stat, sys, traceback, types
HERE=Path(__file__).resolve().parent
INPUTS_SHA="3a49a730dd988b4839a7ef5b6a85dd16b273c776e1d01ec131c91cd4c895926d"
MANIFEST_SHA="e7aa2de3bf3e5fdb02486a46a45fc1588762c3f088dfa0b7203f6433ddb3f2cc"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
    if not ok:raise ValueError("complete independent reference31216: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(path):
    st=path.lstat()
    return {k:getattr(st,k) for k in FIELDS}
def read(path):
    path=Path(path).absolute();need(path.resolve(strict=True)==path,"physical canonical input")
    before=physical(path)
    need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"]==1,"single-link regular input")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        need({k:getattr(os.fstat(fd),k) for k in FIELDS}==before,"same opened input")
        with os.fdopen(fd,"rb",closefd=False) as stream:raw=stream.read()
        need({k:getattr(os.fstat(fd),k) for k in FIELDS}==before==physical(path)
             and len(raw)==before["st_size"],"complete stable bytes")
    finally:os.close(fd)
    return raw,dict(bytes=len(raw),sha256=sha(raw),physical=before)
def write(path,raw,mode=0o644):
    need(not path.exists() and not path.is_symlink(),"new file only")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(mode);check,row=read(path)
    need(check==raw and stat.S_IMODE(row["physical"]["st_mode"])==mode,"whole written file")
    return dict(path=str(path),**row)
def save(path,value):return write(path,encoded(value))
def module(path,name):
    raw,_=read(path);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def clean(r):
    return r.get("started") is True and r.get("exit_code")==0 and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True and r.get("stderr_bytes")==0 and not any(r.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error"))
def inputs():
    lock_raw,_=read(HERE/"inputs.json");need(sha(lock_raw)==INPUTS_SHA,"whole fixed input lock");lock=json.loads(lock_raw);records={}
    need(lock["schema"]=="heptatorch.reference31216.complete-source-inputs.v1" and len(lock["files"])==12,"all complete fixed source dependencies")
    for name,row in lock["files"].items():
        path=HERE/name;raw,current=read(path)
        need(current["bytes"]==row["bytes"] and current["sha256"]==row["sha256"]
             and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_sha"],"complete fixed Git dependency "+name)
        records[str(path)]=current
    for path in (HERE/"prepare.py",HERE/"inputs.json"):
        _,records[str(path)]=read(path)
    return lock,records
def source_paths():
    lock,_=inputs()
    return [HERE/"prepare.py",HERE/"inputs.json",*(HERE/name for name in lock["files"])]
def clone_runtime(frozen,destination,manifest,rt):
    rows={row["path"]:row for row in manifest["members"]}
    need(len(rows)==len(manifest["members"])==4272 and manifest["version"]==[3,12,16]
         and manifest["third_party_packages_included"] is False,"entire exact runtime manifest")
    before=rt.census(frozen,rows);destination.mkdir(mode=0o755)
    for name,row in rows.items():
        p=PurePosixPath(name);target=destination/name
        need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name
             and target.parent.resolve(strict=True).is_relative_to(destination),"complete confined original member")
        if row["kind"]=="directory":target.mkdir();target.chmod(row["mode"])
        elif row["kind"]=="symlink":
            need(not os.path.isabs(row["target"]),"original relative internal link")
            os.symlink(row["target"],target)
        elif row["kind"]=="file":
            raw,record=read(frozen/name)
            need(record["bytes"]==row["bytes"] and record["sha256"]==row["sha256"]
                 and record["physical"]==before[name]["physical"],"whole unchanged frozen runtime source")
            write(target,raw,row["mode"])
        else:raise ValueError("unknown original member")
    copied=rt.census(destination,rows)
    need(before==rt.census(frozen,rows),"every frozen runtime entry unchanged by full copy")
    for name,row in copied.items():
        if row["kind"]=="file":
            a,b=before[name]["physical"],row["physical"]
            need((a["st_dev"],a["st_ino"])!=(b["st_dev"],b["st_ino"]),"all copied runtime files independent")
    return rows,before,copied
def execute(supervisor,argv,path,timeout,cwd):
    path.mkdir(parents=True,exist_ok=False)
    save(path/"request.json",dict(argv=argv,cwd=str(cwd),timeout_seconds=timeout))
    receipt=None
    try:receipt=supervisor.execute(argv,path,timeout,cwd=cwd,mirror_stderr=False)
    finally:
        if receipt is not None:save(path/"observed-receipt.json",receipt)
    need(isinstance(receipt,dict) and clean(receipt),"complete original supervised process: "+path.name)
    for channel in ("stdout","stderr"):
        raw,_=read(path/("runner."+channel))
        need(len(raw)==receipt[channel+"_bytes"] and sha(raw)==receipt[channel+"_sha256"],"whole original stream")
    need(json.loads((path/"runner.json").read_bytes())==receipt,"whole original receipt")
    return receipt
def private_census(root):
    files={};inodes=set()
    for current,dirs,names in os.walk(root):
        need(not any((Path(current)/n).is_symlink() for n in dirs),"ordinary complete private directories")
        for name in sorted(names):
            path=Path(current)/name;raw,row=read(path);identity=row["physical"];inode=identity["st_dev"],identity["st_ino"]
            need(inode not in inodes and not name.endswith((".pyc",".pyo")),"all independent original private source files")
            inodes.add(inode);files[path.relative_to(root).as_posix()]=row
    return files

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and tuple(sys.version_info[:3])==(3,12,16),"actual exact isolated CPython3.12.16 orchestration")
    frozen=args.runtime.absolute();out=args.output.absolute()
    need(frozen.resolve(strict=True)==frozen and out.parent.resolve(strict=True)==out.parent
         and not out.exists() and not out.is_symlink() and not out.is_relative_to(frozen)
         and not frozen.is_relative_to(out),"independent fresh preparation and frozen runtime")
    need(shutil.disk_usage(out.parent).free>=21*(1<<30),"original initial deployment disk floor")
    lock,bound=inputs();out.mkdir(mode=0o700)
    write(out/"executed.py",read(Path(__file__).resolve())[0])
    report=dict(schema="heptatorch.reference31216.independent-preparation.v1",status="RUNNING",
        output=str(out),frozen_runtime=str(frozen),exact_python_version=[3,12,16],
        source_only=False,reference_installation_executed=False,Torch_installation_acceptance_executed=False,
        native_HIA_executed=False,original35_executed=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False,stages=[])
    rows=frozen_before=None;failed=False
    try:
        rt=module(HERE/"basis-runtime-deploy.py","complete_original_runtime_census")
        packed=base64.b64decode(read(HERE/"basis-runtime-manifest.json.gz.b64")[0].strip(),validate=True)
        raw=gzip.decompress(packed);need(sha(raw)==MANIFEST_SHA,"whole original runtime manifest")
        manifest=json.loads(raw);bootstrap=out/"bootstrap-runtime"
        rows,frozen_before,copied=clone_runtime(frozen,bootstrap,manifest,rt)
        save(out/"runtime-copy.json",dict(manifest_sha256=sha(raw),source=frozen_before,copy=copied))
        python=bootstrap/"bin/python3.12";python_raw,python_identity=read(python)
        adapter=module(HERE/"source.py","reference31216_exact_installer_source")
        need({k:python_identity[k] for k in ("bytes","sha256")}==adapter.PYTHON,"actual complete new interpreter")
        capsule=lzma.compress(python_raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
        need(dict(bytes=len(capsule),sha256=sha(capsule))==adapter.CAPSULE
             and lzma.decompress(capsule)==python_raw,"complete new fixed Python capsule and inverse")
        derived,proof=adapter.transform(read(HERE/"basis-environment.py")[0])
        adapter.inverse(derived);derived_path=out/"derived/environment.py"
        write(derived_path,derived);save(out/"installer-source-inverse.json",proof)
        deployment=module(HERE/"basis/deployment/deployment.py","reference_original_deployment_basis")
        def basis_bind(path,expected=None):
            data,row=read(path);need(expected is None or row["sha256"]==expected,"whole deployment basis")
            return data
        originals,original_lock=deployment.read_basis(basis_bind)
        extra={
          "tools/strict_private_reference_v1/dependencies.py":"basis-dependencies.py",
          "tools/strict_private_reference_v1/prepare.py":"basis-private-prepare.py",
          "tools/strict_private_reference_v1/private-site-packages.pth":"private-site-packages.pth",
          "tests/rankn_float_copysign_v1/reference_environment.py":"basis-reference-environment.py",
          "tools/ci/typed_leaf_hole2894_v1/environment.py":"basis-environment.py",
        }
        for target,source in extra.items():
            data,_=read(HERE/source)
            need(target not in originals or originals[target]==data,"all retained fixed source roles agree")
            originals[target]=data
        repositories={}
        for role in ("a","b"):
            root=out/("repository-"+role);root.mkdir()
            for name,data in originals.items():
                target=root/name;write(target,data);bound[str(target)]=read(target)[1]
            capsule_path=root/"artifacts/current_runtime/f64_factory3485_reference31216_v1/python3.12.xz"
            write(capsule_path,capsule);bound[str(capsule_path)]=read(capsule_path)[1]
            repositories[role]=root
        supervisor=module(repositories["a"]/"tests/current_runtime_process.py","reference_original_process_supervisor")
        probe="import sys,json,ssl,sqlite3,ctypes,zlib,lzma,bz2,hashlib,math,decimal,unicodedata,resource; assert tuple(sys.version_info[:3])==(3,12,16); ctypes.CDLL(None); print(json.dumps(dict(version=list(sys.version_info[:3]),executable=sys.executable,prefix=sys.prefix)))"
        record=execute(supervisor,[str(python),"-I","-S","-B","-c",probe],out/"processes/bootstrap-probe",60,out)
        report["stages"].append(dict(name="bootstrap-probe",receipt=record))
        installations={};private={}
        for role in ("a","b"):
            repository=repositories[role];installed=out/("installed-"+role);evidence=out/("environment-"+role)
            print(json.dumps(dict(stage="original-seven-installation-"+role,state="starting")),flush=True)
            argv=[str(python),"-I","-S","-B",str(derived_path),"--repository",str(repository),
                  "--prefix",str(installed),"--output",str(evidence)]
            report["reference_installation_executed"]=True
            receipt=execute(supervisor,argv,out/("processes/original-seven-"+role),7500,repository)
            value=json.loads(read(evidence/"report.json")[0])
            need(value["status"]=="PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT"
                 and len(value["processes"])==7 and value["python_identity"]==adapter.PYTHON
                 and value["actual_import"]["python_version"]==[3,12,16]
                 and value["actual_Torch_import_executed"] is True,"all original installation acceptance predicates")
            need(all(p["exit_code"]==0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                 and not p["timed_out"] for p in value["processes"]),"all seven actual terminal records")
            need(all(isinstance(p["argv"],list) and p["argv"] for p in value["processes"]),"complete original argv population")
            wheel=Path(value["wheel"]);wheel_raw,wheel_identity=read(wheel)
            need(wheel_identity["bytes"]==209530490 and wheel_identity["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","whole original wheel")
            write(repository/"build/pytorch-reference-wheel.whl",wheel_raw)
            install_raw,_=read(evidence/"install.json")
            for name in ("pytorch-install.json","pytorch-reference-support-install.json"):
                write(repository/"build"/name,install_raw)
            report["stages"].append(dict(name="original-seven-"+role,receipt=receipt,original_report=value))
            for path in (evidence/"report.json",evidence/"install.json",evidence/"actual-import.json",wheel):
                bound[str(path)]=read(path)[1]
            installations[role]=dict(prefix=str(installed),report=str(evidence/"report.json"),wheel=wheel_identity)
            report["Torch_installation_acceptance_executed"]=True
            final=out/("reference-"+role);copy_out=out/("private-copy-"+role);copy_out.mkdir()
            argv=[str(python),"-I","-S","-B",str(repository/"tools/strict_private_reference_v1/prepare.py"),
                  "--installed-prefix",str(installed),"--wheel",str(wheel),"--output",str(final),
                  "--manifest",str(copy_out/"copied-manifest.json"),"--report",str(copy_out/"report.json")]
            receipt=execute(supervisor,argv,out/("processes/original-private-copy-"+role),900,repository)
            value=json.loads(read(copy_out/"report.json")[0])
            need(value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                 and value["wheel_members"]==12567 and value["wheel_member_bytes"]==751277549
                 and value["all_regular_files"] and value["all_single_link"]
                 and value["all_private_inodes_unique"] and value["public_installation_not_reused"],
                 "whole unchanged original private installation reader")
            report["stages"].append(dict(name="original-private-copy-"+role,receipt=receipt,original_report=value))
            argv=[str(final/"bin/python3.12"),"-I","-B",
                  str(repository/"tools/strict_private_reference_v1/dependencies.py"),"verify",
                  "--plan",str(evidence/"dependency-plan.json"),"--prefix",str(final),
                  "--output",str(copy_out/"actual-private-import.json")]
            receipt=execute(supervisor,argv,out/("processes/original-private-import-"+role),300,repository)
            imported=json.loads(read(copy_out/"actual-private-import.json")[0])
            need(imported["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
                 and imported["python_version"]==[3,12,16]
                 and imported["prefix"]==str(final) and imported["reference_import_executed"] is True,
                 "original actual import and interoperability checks in each final private prefix")
            report["stages"].append(dict(name="original-private-import-"+role,receipt=receipt,original_report=imported))
            private[role]=final

        pair={role:private_census(path) for role,path in private.items()}
        a={(r["physical"]["st_dev"],r["physical"]["st_ino"]) for r in pair["a"].values()}
        b={(r["physical"]["st_dev"],r["physical"]["st_ino"]) for r in pair["b"].values()}
        need(not a&b,"every complete private reference file has an independent inode")
        save(out/"complete-private-pair.json",dict(files=pair,all_file_inodes_disjoint=True,
            role_files={role:len(files) for role,files in pair.items()},
            role_bytes={role:sum(r["bytes"] for r in files.values()) for role,files in pair.items()}))
        snapshot_out=out/"independent-original-snapshots"
        argv=[str(python),"-I","-S","-B",
              str(repositories["a"]/"tools/current_runtime/successor_admission/prepare_reference_independent.py"),
              "--source-repository",str(repositories["a"]),"--candidate",str(repositories["b"]),
              "--torch-python",str(private["a"]/"bin/python3.12"),
              "--oracle-lock",str(out/"snapshot-preparation.lock"),"--output",str(snapshot_out)]
        receipt=execute(supervisor,argv,out/"processes/original-independent-snapshots",2100,repositories["a"])
        snapshot=json.loads(read(snapshot_out/"report.json")[0])
        need(snapshot["status"]=="PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS"
             and snapshot["installed_members_per_copy"]==12567
             and snapshot["installed_bytes_per_copy"]==751277549
             and snapshot["all_snapshot_link_counts_one"] is True and snapshot["all_snapshot_inodes_distinct"] is True
             and snapshot["actual_preparation_processes"]==snapshot["successful_preparation_processes"]==2,
             "both unchanged original900-second snapshot preparation stages and every member")
        report["stages"].append(dict(name="original-independent-snapshots",receipt=receipt,original_report=snapshot))
        need(pair=={role:private_census(path) for role,path in private.items()},
             "both complete installed private populations unchanged by original snapshot preparation")
        need(read(derived_path)[0]==derived and adapter.inverse(derived)[0]==read(HERE/"basis-environment.py")[0],
             "entire actual installer and original inverse remain unchanged")
        for path,record in bound.items():need(read(Path(path))[1]==record,"whole fixed preparation source remains physically unchanged")
        need(rt.census(frozen,rows)==frozen_before,"every frozen runtime file, directory and link unchanged after all installation checks")
        need(shutil.disk_usage(out).free>=20*(1<<30),"original final deployment disk floor")
        report.update(status="PASS_TWO_COMPLETE_INDEPENDENT_REFERENCE31216_INSTALLATIONS_AND_ORIGINAL_SNAPSHOTS_ONLY",
            complete_installations=installations,private_references={k:str(v) for k,v in private.items()},
            repositories={k:str(v) for k,v in repositories.items()},original_installation_processes=14,
            original_private_preparation_processes=2,original_snapshot_preparation_processes=2,
            original_final_private_import_processes=2,
            immutable_snapshot_members_per_copy=12567,immutable_snapshot_bytes_per_copy=751277549,
            all_reference_file_inodes_disjoint=True,all_fixed_sources_unchanged=True,frozen_runtime_unchanged=True)
    except BaseException:
        failed=True;report.update(status="FAIL_REFERENCE31216_PREPARATION_RETAINED",error=traceback.format_exc())
    finally:
        report["fixed_source_inputs"]=bound
        if rows is not None:
            try:
                after=rt.census(frozen,rows)
                report["frozen_runtime_unchanged"]=(after==frozen_before)
                if after!=frozen_before:failed=True;report["status"]="FAIL_FROZEN_REFERENCE_RUNTIME_CHANGED"
            except BaseException:
                failed=True;report["status"]="FAIL_FROZEN_REFERENCE_RUNTIME_RECHECK"
                report["runtime_recheck_error"]=traceback.format_exc()
        raw=encoded(report);write(out/"report.json",raw);packed=gzip.compress(raw,mtime=0)
        write(out/"report.json.gz",packed)
        summary=dict(status=report["status"],report_bytes=len(raw),report_sha256=sha(raw),
            gzip_bytes=len(packed),gzip_sha256=sha(packed),output=str(out),
            reference_installation_executed=report["reference_installation_executed"],
            Torch_installation_acceptance_executed=report["Torch_installation_acceptance_executed"],
            native_HIA_executed=False,original35_executed=False,numerical_qualification_transferred=False)
        save(out/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
    return 1 if failed else 0
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--runtime",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    return run(p.parse_args())
if __name__=="__main__":raise SystemExit(main())

#!/usr/bin/env python3
"""Prepare one fresh fixed-Python, fixed-wheel reference; retain complete process captures."""
import argparse,hashlib,json,lzma,os,shutil,signal,subprocess,sys,time,traceback
from pathlib import Path

PYTHON=dict(bytes=8020928,sha256="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f")
PYTHON_XZ=dict(bytes=2117544,sha256="fe6f3a9e2d7692aaa69265a46417794c6eb5c1f5b61d6ae35e02a541b2b5b9f0")
WHEEL=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
DEPENDENCIES="e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path);before=path.stat()
    with path.open("rb")as h:result=dict(bytes=before.st_size,sha256=hashlib.file_digest(h,"sha256").hexdigest())
    after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns),"complete unchanged file read "+str(path))
    return result
def save(path,value):
    with path.open("x")as h:json.dump(value,h,indent=2,sort_keys=True,allow_nan=False);h.write("\n")
def run(argv,directory,timeout=1800,allow_stderr=False):
    directory.mkdir(parents=True,exist_ok=False)
    overrides=dict(PYTHONDONTWRITEBYTECODE="1",ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",
                   MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PIP_NO_INPUT="1",PIP_DISABLE_PIP_VERSION_CHECK="1")
    save(directory/"request.json",dict(argv=argv,timeout_seconds=timeout,environment_overrides=overrides,
                                       stderr_permitted_for_installation_only=allow_stderr))
    start=time.monotonic()
    p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       env=dict(os.environ,**overrides),start_new_session=True)
    timed_out=False
    try:stdout,stderr=p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=20)
    (directory/"stdout").write_bytes(stdout);(directory/"stderr").write_bytes(stderr)
    terminal=dict(argv=argv,pid=p.pid,exit_code=p.returncode,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,
                  stdout=pin(directory/"stdout"),stderr=pin(directory/"stderr"),elapsed_seconds=time.monotonic()-start,
                  stderr_permitted_for_installation_only=allow_stderr)
    save(directory/"terminal.json",terminal)
    if p.returncode or timed_out or (stderr and not allow_stderr):
        print(json.dumps(dict(stage=directory.name,stdout_tail=stdout[-16000:].decode(errors="replace"),
                              stderr_tail=stderr[-16000:].decode(errors="replace"))),flush=True)
    need(p.returncode==0 and not timed_out and (allow_stderr or not stderr),"complete actual process success "+directory.name)
    return terminal
def main():
    q=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","prefix","output"):q.add_argument("--"+name,type=Path,required=True)
    a=q.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use -I -S -B")
    need(sys.version_info[:2]==(3,12),"CPython3.12 venv bootstrap")
    repo=a.repository.resolve(strict=True);prefix=a.prefix.absolute();out=a.output.absolute()
    need(not prefix.exists(),"fresh private reference prefix");out.mkdir(parents=True,exist_ok=False)
    dependency=repo/"tools/strict_private_reference_v1/dependencies.py"
    compressed=repo/"artifacts/current_runtime/typed_leaf_hole2894_v1/python3.12.xz"
    paths=[Path(__file__).resolve(),dependency,compressed,repo/"compatibility/pytorch-oracle-lock.json",
           repo/"compatibility/pytorch-reference-requirements.txt"]
    before={str(p):pin(p)for p in paths};save(out/"inputs-before.json",before)
    need(pin(dependency)["sha256"]==DEPENDENCIES and pin(compressed)==PYTHON_XZ,"fixed complete dependency verifier and Python capsule")
    processes=[]
    try:
        prefix.parent.mkdir(parents=True,exist_ok=True)
        need(shutil.disk_usage(prefix.parent).free>=6*(1<<30),"six GiB available for reference installation")
        processes.append(run([sys.executable,"-I","-B","-m","venv","--copies",str(prefix)],out/"processes/01-venv",300,True))
        python=prefix/"bin/python3.12"
        need(python.is_file() and not python.is_symlink(),"private venv copied Python regular file")
        initial=pin(python)
        decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed.read_bytes())
        need(decoder.eof and not decoder.unused_data and dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==PYTHON,
             "entire fixed Python and XZ CRC/EOF")
        python.write_bytes(raw);python.chmod(0o755)
        need(pin(python)==PYTHON,"actual reference executable exact pin")
        (out/"inputs").mkdir()
        with (out/"inputs/python3.12").open("xb")as h:h.write(raw)
        save(out/"python-admission.json",dict(initial_venv_copy=initial,fixed_actual_python=pin(python),
                                              stored_exact_python=pin(out/"inputs/python3.12"),private_prefix=str(prefix)))
        oracle=json.loads((repo/"compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
        wheel_url=oracle["wheel"]["url"]+"#sha256="+oracle["wheel"]["sha256"]
        need(oracle["wheel"]["sha256"]==WHEEL["sha256"],"fixed official wheel")
        wheels=out/"wheels";wheels.mkdir()
        pip=[str(python),"-I","-B","-m","pip","--isolated","--disable-pip-version-check","--cache-dir",str(prefix.parent/"pip-cache")]
        processes.append(run([*pip,"download","--no-deps","--require-hashes","--dest",str(wheels),wheel_url],out/"processes/02-wheel",1800,True))
        wheel=wheels/oracle["wheel"]["filename"];need(pin(wheel)==WHEEL,"complete official Torch wheel")
        processes.append(run([*pip,"install","--dry-run","--ignore-installed","--only-binary=:all:","--report",str(out/"resolution.json"),
                              wheel_url,"-r",str(repo/"compatibility/pytorch-reference-requirements.txt")],
                              out/"processes/03-resolution",1800,True))
        processes.append(run([sys.executable,"-I","-S","-B",str(dependency),"plan","--resolution",str(out/"resolution.json"),
                              "--requirements",str(out/"dependencies.lock"),"--output",str(out/"dependency-plan.json")],
                              out/"processes/04-lock",300))
        processes.append(run([*pip,"install","--no-compile","--no-deps","--require-hashes","--force-reinstall",
                              "--report",str(out/"install.json"),"-r",str(out/"dependencies.lock"),wheel_url],
                              out/"processes/05-install",1800,True))
        processes.append(run([*pip,"check"],out/"processes/06-pip-check",300,True))
        processes.append(run([str(python),"-I","-B",str(dependency),"verify","--plan",str(out/"dependency-plan.json"),
                              "--prefix",str(prefix),"--output",str(out/"actual-import.json")],out/"processes/07-actual-import",300))
        imported=json.loads((out/"actual-import.json").read_bytes())
        need(imported["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT" and imported["reference_import_executed"],
             "actual fresh dependency imports")
        after={str(p):pin(p)for p in paths};need(after==before,"all original environment producers unchanged")
        need(pin(python)==PYTHON and pin(wheel)==WHEEL,"entire fixed reference interpreter and wheel after installation")
        save(out/"inputs-after.json",after)
        report=dict(status="PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT",python=str(python),wheel=str(wheel),
                    python_identity=PYTHON,wheel_identity=WHEEL,processes=processes,actual_import=imported,
                    actual_Torch_import_executed=True,fixed_three_loaded_reference_gate_not_yet_run=True,
                    complete_fixed_private17467_environment_verified=False,private_installed_prefix_archived=False,
                    exact_python_and_official_wheel_archived=True,dependency_resolution_and_actual_import_metadata_archived=True,
                    native_HIA_executed=False,full_pytorch_rewrite_complete=False)
        save(out/"report.json",report);print(json.dumps({k:report[k]for k in ("status","python","wheel")}),flush=True)
    except BaseException:
        save(out/"failure.json",dict(status="FAIL_FRESH_FIXED_REFERENCE_ENVIRONMENT",traceback=traceback.format_exc(),processes=processes))
        raise
if __name__=="__main__":main()

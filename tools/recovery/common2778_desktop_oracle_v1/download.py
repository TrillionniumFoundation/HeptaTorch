"""Acquire only the complete fixed public wheel, using the whole original process supervisor."""
import hashlib,importlib.util,json,os,shutil,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
INSTALL=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v1")
WHEEL=HERE/"torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl"
URL="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"
EXPECTED=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
PROFILE=dict(schema="heptatorch.common2778.desktop-wheel-acquisition.resources.v1",
    startup_disk_bytes=3*(1<<30),startup_memory_bytes=3*(1<<30),
    running_disk_reserve_bytes=2*(1<<30),running_memory_reserve_bytes=2*(1<<30),
    output_cap_bytes=512*(1<<20),stop_before_output_bytes=480*(1<<20),sampling_seconds=2,
    native_or_Torch_execution=False,scope="this public-wheel acquisition root only; separate original installation has its unchanged full profile")

def need(value,message):
    if not value:raise ValueError(message)
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as out:json.dump(value,out,indent=2,sort_keys=True);out.write("\n")
def identity(path):
    with path.open("rb") as stream:digest=hashlib.file_digest(stream,"sha256").hexdigest()
    return dict(bytes=path.stat().st_size,sha256=digest)
def observation():
    total=allocated=0
    for p in HERE.rglob("*"):
        need(not p.is_symlink(),"no unexpected wheel-acquisition symlink")
        if p.is_file():s=p.stat();total+=s.st_size;allocated+=s.st_blocks*512
    mem=int(next(s.split()[1] for s in Path("/proc/meminfo").read_text().splitlines()
                 if s.startswith("MemAvailable:")))*1024
    return dict(disk_free_bytes=shutil.disk_usage(HERE).free,memory_available_bytes=mem,
                output_logical_bytes=total,output_allocated_bytes=allocated)
def violation(row,startup=False):
    for ok,label in (
      (row["disk_free_bytes"]>=PROFILE["startup_disk_bytes" if startup else "running_disk_reserve_bytes"],"WHEEL_DISK_RESERVE"),
      (row["memory_available_bytes"]>=PROFILE["startup_memory_bytes" if startup else "running_memory_reserve_bytes"],"WHEEL_MEMORY_RESERVE"),
      (max(row["output_logical_bytes"],row["output_allocated_bytes"])<PROFILE["stop_before_output_bytes"],"WHEEL_OUTPUT_BOUND")):
        if not ok:return label
    return None

def main():
    need(not WHEEL.exists() and not (HERE/"processes").exists(),"fresh whole-wheel acquisition; failed partials must remain intact")
    source=INSTALL/"install.py"
    spec=importlib.util.spec_from_file_location("exact_original_install_process_adapter",source)
    installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
    inputs={str(source):identity(source),str(INSTALL/"source/tests/current_runtime_process.py"):
            identity(INSTALL/"source/tests/current_runtime_process.py"),str(Path(__file__)):identity(Path(__file__))}
    initial=observation();save(HERE/"startup.json",dict(profile=PROFILE,observation=initial))
    need(violation(initial,True) is None,"original three/two GiB acquisition reserve")
    directory=HERE/"processes/official-wheel";directory.mkdir(parents=True)
    (HERE/"temporary").mkdir()
    body,proof=installer.derived_process()
    (directory/"complete-process-derived.py").write_bytes(body)
    save(directory/"complete-process-inverse.json",proof)
    module=types.ModuleType("actual_whole_original_wheel_download_process")
    module.__file__=str(INSTALL/"source/tests/current_runtime_process.py")
    env={"PATH":os.defpath,"LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TMPDIR":str(HERE/"temporary")}
    env.update({k:os.environ[k] for k in installer.PROXY_KEYS if k in os.environ})
    module.REFERENCE_INSTALL_ENV=env
    samples=[];last=[0.]
    def observe(tree):
        now=time.monotonic()
        if now-last[0]<PROFILE["sampling_seconds"]:return None
        last[0]=now;row=observation();samples.append(row);return violation(row)
    module.RESOURCE_OBSERVER=observe
    exec(compile(body,str(directory/"complete-process-derived.py"),"exec",dont_inherit=True),module.__dict__)
    argv=["curl","--fail","--silent","--show-error","--location","--retry","2","--output",str(WHEEL),URL]
    save(directory/"request.json",dict(argv=argv,timeout_seconds=600,cwd=str(HERE),
         existing_environment_key_names=sorted(env),environment_values_not_published=True))
    receipt=None
    try:
        receipt=module.execute(argv,directory,600,cwd=HERE)
        save(directory/"process.json",receipt)
        need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and receipt["stderr_bytes"]==0 and not receipt.get("timed_out") and not receipt.get("resource_violation")
             and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
             and not receipt["running_descendants_after_cleanup"],"whole original actual download process qualification")
        need(identity(WHEEL)==EXPECTED,"every byte of the exact fixed original official wheel")
        need(all(identity(Path(p))==pin for p,pin in inputs.items()),"whole download and original supervisor source unchanged")
        final=observation();need(violation(final) is None,"complete final wheel-acquisition reserves")
        save(HERE/"report.json",dict(schema="heptatorch.common2778.desktop-official-wheel.v1",
            status="PASS_ACTUAL_PUBLIC_WHEEL_FULL_BYTES_AND_ORIGINAL_PROCESS",
            wheel=dict(path=str(WHEEL),**EXPECTED),actual_request=argv,process=receipt,profile=PROFILE,
            initial=initial,final=final,resource_samples=samples,source_inputs=inputs,
            full_ZIP_member_and_CRC_check_pending_original_install_verify=True,
            Torch_or_native_executed=False,new_numeric_qualification=False))
        print(json.dumps(dict(status="PASS_ACTUAL_PUBLIC_WHEEL_FULL_BYTES_AND_ORIGINAL_PROCESS",
            bytes=EXPECTED["bytes"],sha256=EXPECTED["sha256"],elapsed=receipt["elapsed_seconds"])),flush=True)
    except BaseException:
        save(HERE/"failure.json",dict(status="FAIL_ACTUAL_WHEEL_ACQUISITION_PRESERVED",
            traceback=traceback.format_exc(),process=receipt,resource_samples=samples,source_inputs=inputs,
            partial_wheel=dict(path=str(WHEEL),identity=identity(WHEEL)) if WHEEL.is_file() else None,
            old_outputs_deleted=False))
        raise
    finally:
        save(HERE/"resource-final.json",dict(profile=PROFILE,observation=observation(),samples=samples))

if __name__=="__main__":main()

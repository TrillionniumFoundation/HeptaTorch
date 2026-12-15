#!/usr/bin/env python3
"""Archive all retained original Sum32 sources, failed attempt and complete new execution."""
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import types

TASK=Path("/data/heptatorch-1b03-originalsum32-evidence-v1")
RUN=Path("/data/heptatorch-1b03-originalsum32-run-v2")
SOURCE=Path("/data/heptatorch-1b03-originalsum32-src-v2")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
ARCHIVER_SHA="5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
VERIFIER_SHA="f6cbd2de000abb7fd415ee7e4fbcdecf29d0c81d4fbc500bd7a5b67668ae059c"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
RUNTIME_SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"

def need(value,message):
    if not value: raise ValueError(message)

def identity(path):
    info=path.lstat();h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    after=path.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(info)==fields(after),"whole file stable during read")
    return dict(bytes=info.st_size,sha256=h.hexdigest())

def load(path):return json.loads(path.read_bytes())
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def module(path,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"unchanged assertions and isolated execution")
    process=TASK/"archive-process";process.mkdir(exist_ok=False)
    report=dict(status="FAIL_ARCHIVE_INCOMPLETE",qualification="transport-only",native_executed=False)
    exit_code=1
    try:
        control=TASK/"control"
        need(identity(control/"archive_evidence.py")["sha256"]==ARCHIVER_SHA and identity(control/"verify_archive.py")["sha256"]==VERIFIER_SHA,"fixed complete archive and verifier sources")
        authority=load(control/"sum32-v2-authority.json")
        need(authority["job_id"]=="1a278ecc36c-10ced-1cd9f" and authority["state"]=="succeeded" and authority["exit_code"]==0
             and authority["output_complete"] is True and authority["output_durable"] is True and not authority["timed_out"]
             and authority["log_errors"]=={"stdout":None,"stderr":None},"actual complete original H process authority")
        outer=load(RUN/"process/receipt.json")
        need(outer["exit_code"]==0 and outer["stdout_EOF"] and outer["stderr_EOF"],"actual coordinator complete exit")
        for name in ("stdout","stderr"):
            need(identity(RUN/("process/coordinator."+name))==outer[name],"entire actual coordinator stream")
        qualified=load(RUN/"qualification/report.json")
        numeric=load(RUN/"qualification/native/report.json")
        need(qualified["status"]=="PASS_FULL_ORIGINAL_SUM32_ON_COMMON2019" and qualified["native_executed"] is True
             and qualified["case_count"]==32 and qualified["completed_reference_events"]==626
             and qualified["all32_native_EOF"] is True and qualified["all_inputs_unchanged"] is True
             and qualified["complete_build_binding_before_and_after_equal"] is True
             and qualified["complete_current_native_artifacts"]==117,"actual full32 and complete current image")
        need(qualified["source_sha256"]==RUNTIME_SOURCE and qualified["native_sha256"]==IMAGE
             and qualified["actual_build_sha256"]==BUILD_SHA and qualified["predicate_edits"]==[]
             and qualified["Torch_executed"] is False and qualified["old_PASS_transferred"] is False,"fixed original native scope")
        producer=module(SOURCE/"tests/common2019_originalsum32_v1/source.py","sum32_archive_complete_source")
        inputs=producer.Inputs();inverse=producer.verify(inputs)
        qualifier=module(SOURCE/"tests/common2019_originalsum32_v1/fixture_gate.py","sum32_archive_original_qualifier")
        population=qualifier.qualify_sum32(numeric,BUILD_SHA)
        need(population==qualified["original_qualifier_result"],"entire unchanged original final qualifier")
        need(load(RUN/"qualification/native/complete2019-build-before.json")==load(RUN/"qualification/complete2019-build-after.json"),
             "complete selected117 artifact and full ancestor bindings equal")
        need(identity(BUILD/"native/build.json")["sha256"]==BUILD_SHA
             and identity(BUILD/"native/heptatorch")["sha256"]==IMAGE
             and identity(BUILD/"native/runtime.hepta")["sha256"]==RUNTIME_SOURCE,"exact physical selected HIA and ELF")
        failed=load(Path("/data/heptatorch-1b03-originalsum32-run-v1/qualification/native/report.json"))
        need(failed["status"]=="FAIL" and failed["native_executed"] is False
             and all(r["status"]=="NOT_RUN" for r in failed["all32_execution_index"]),"first pre-native failure retained honestly")
        need(inputs.recheck()==[],"complete frozen and new producer input bytes unchanged")
        roots={"task":Path("/data"),"selected-build":BUILD.parent}
        names=[
          "task/heptatorch-1b03-originalsum32-src",
          "task/heptatorch-1b03-originalsum32-src-v2",
          "task/heptatorch-1b03-originalsum32-run-v1",
          "task/heptatorch-1b03-originalsum32-run-v2",
          "task/heptatorch-1b03-originalsum32-setup",
          "task/heptatorch-1b03-originalsum32-archive-controls-v1",
          "task/heptatorch-1b03-originalsum32-evidence-v1/control",
          "selected-build/common216-v2-b",
        ]
        payload_bytes=0;file_count=0
        for name in names:
            label,relative=name.split("/",1);path=roots[label]/relative
            need(path.is_dir(),"every complete selected root exists")
            for child in path.rglob("*"):
                if child.is_file() and not child.is_symlink():payload_bytes+=child.stat().st_size;file_count+=1
        free=shutil.disk_usage(TASK).free
        need(free>=3*payload_bytes+256*1024*1024,"complete uncompressed archive, compression and readback budget")
        save(process/"preflight.json",dict(selected_roots={k:str(v) for k,v in roots.items()},includes=names,
            physical_file_count=file_count,physical_payload_bytes=payload_bytes,free_bytes=free,minimum_free_bytes=3*payload_bytes+256*1024*1024))
        archiver=module(control/"archive_evidence.py","sum32_archive_fixed_pack")
        manifest=archiver.pack(TASK/"archive",roots,names)
        need(manifest["missing_inputs"]==[],"no source, failed attempt or raw case omitted")
        argv=[sys.executable,"-I","-S","-B",str(control/"verify_archive.py"),"--archive-directory",str(TASK/"archive"),"--output",str(TASK/"archive-readback.json")]
        save(process/"verify-request.json",dict(argv=argv))
        with (process/"verify.stdout").open("xb") as stdout,(process/"verify.stderr").open("xb") as stderr:
            child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr)
        save(process/"verify-receipt.json",dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,
            stdout=identity(process/"verify.stdout"),stderr=identity(process/"verify.stderr")))
        need(child.returncode==0,"whole tar and all physical files independently read back")
        raw_archive=TASK/"archive/native-evidence.tar"
        packed=TASK/"complete-originalsum32-sources-build-and-raw.tar.xz"
        with raw_archive.open("rb") as source,packed.open("xb") as target:
            with lzma.LZMAFile(target,"w",preset=6) as compressed:
                shutil.copyfileobj(source,compressed,1024*1024)
        digest=hashlib.sha256();size=0
        with lzma.open(packed,"rb") as source:
            for block in iter(lambda:source.read(1024*1024),b""):digest.update(block);size+=len(block)
        need(dict(bytes=size,sha256=digest.hexdigest())==identity(raw_archive),"every compressed archive byte decodes to the complete verified tar")
        need(inputs.recheck()==[],"original numeric source bytes still unchanged after archive")
        report.update(status="PASS_COMPLETE_ORIGINALSUM32_ARCHIVE_READBACK",actual_original32_qualification=qualified["status"],
            original_final_qualifier=population,case_count=32,reference_events=626,native_transports=32,
            source_inverse=inverse,uncompressed_archive=identity(raw_archive),compressed_archive=identity(packed),
            archive_manifest=identity(TASK/"archive/manifest.json"),complete_readback=identity(TASK/"archive-readback.json"),
            all_selected_original_files_preserved=True,first_failed_attempt_preserved=True,
            full_project_status="HOLD",full_pytorch_rewrite_complete=False)
        exit_code=0
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    finally:save(TASK/"archive-report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("source_inverse","original_final_qualifier")},sort_keys=True))
    return exit_code

if __name__=="__main__":
    raise SystemExit(main())

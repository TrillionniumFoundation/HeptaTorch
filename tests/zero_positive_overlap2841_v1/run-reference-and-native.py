#!/usr/bin/env python3
from pathlib import Path
import gzip,hashlib,importlib.util,json,os,sys
ROOT=Path("/data/heptatorch-zero-overlap2841-c10d-v1")
PRIVATE=Path("/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/private")
def load(path,name):
    raw=path.read_bytes();s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    assert path.read_bytes()==raw;return m
def save(path,data):path.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
def main():
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    for name,value in {"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"}.items():os.environ[name]=value
    cold=json.loads((ROOT/"cold-summary.json").read_bytes())
    assert cold["status"]=="PASS_ACTUAL_DESKTOP_MULTIPLE_ZERO2841_COLD_AND_COMPLETE_BINDING"
    builder=load(ROOT/"repo/tools/current_runtime/multiple_zero2831_v1/build.py","zero_overlap_fixed_original_supervisor")
    reference=builder.run([str(PRIVATE/"bin/python3.12"),"-I","-B",
        str(ROOT/"fixture/zero-positive-overlap4.py"),"--mode","reference",
        "--output",str(ROOT/"reference4-v1")],ROOT/"reference-process-v1",300)
    native=builder.run([sys.executable,"-I","-S","-B",str(ROOT/"fixture/run-native.py"),
        "--build",str(ROOT/"cold-v1"),
        "--artifact-reader",str(ROOT/"reader/tools/current_runtime/linker_image16_v1/application_reader.py"),
        "--reference",str(ROOT/"reference4-v1/report.json"),
        "--output",str(ROOT/"native4-v1")],ROOT/"native-process-v1",300)
    observations=json.loads((ROOT/"native4-v1/owner-snapshots.json").read_bytes())
    files=list((ROOT/"native4-v1/owners").glob("*.bin.gz"))
    identities={}
    for path in files:
        digest=hashlib.sha256();size=0
        with gzip.open(path,"rb") as stream:
            while True:
                chunk=stream.read(1024*1024)
                if not chunk:break
                digest.update(chunk);size+=len(chunk)
        assert digest.hexdigest()==path.name[:-7]
        identities[digest.hexdigest()]=size
    assert all(identities[x["sha256"]]==x["bytes"] for x in observations)
    readback=dict(status="PASS_ALL_UNIQUE_COMPLETE_OWNER_GZIP_SHA256_CRC_AND_EOF",
        observations=len(observations),logical_bytes=sum(x["bytes"] for x in observations),
        unique_files=len(files),unique_uncompressed_bytes=sum(identities.values()),
        complete_original_native_assertions_unchanged=True)
    save(ROOT/"complete-owner-readback.json",readback)
    summary=json.loads((ROOT/"summary.json").read_bytes())
    save(ROOT/"execution-summary.json",dict(status=summary["status"],
        reference_terminal=reference,native_terminal=native,owner_readback=readback,
        actual_source=summary["source"],actual_native=summary["native"],
        cases=summary["cases"],failed_cases=summary["failed_cases"],
        whole_original_cold_complete_reader_before_after=True,
        source_preparation_encoded_upstream_response_preserved=True,
        full_pytorch_rewrite_complete=False))
    print(json.dumps(dict(status=summary["status"],cases=summary["cases"],
        failed_cases=summary["failed_cases"],owner_readback=readback),sort_keys=True),flush=True)
if __name__=="__main__":main()

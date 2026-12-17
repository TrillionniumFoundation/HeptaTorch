#!/usr/bin/env python3
"""Apply the unchanged original four-case observer to the fully bound 2849 ELF."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

HERE=Path(__file__).resolve().parent
BINDING_SHA="743b8eb6b957260c0b69a89d283c15fe26779c22316483c3f389b144cf01689e"
ORIGINAL_DRIVER_SHA="a7433a67c8843125fc39c89edb4184c01d2567489dca81655bad9542e0c6ab70"

def need(value,message):
    if not value:raise AssertionError(message)

def pin(path):
    p=Path(path)
    with p.open("rb") as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,"sha256").hexdigest())

def save(path,data):
    path.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")

def load(path,name):
    before=pin(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,"entire imported adapter unchanged")
    return module

def census(root):
    return {str(p.relative_to(root)):dict(**pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(root.rglob("*")) if p.is_file()}

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--build",type=Path,required=True)
    p.add_argument("--basis-fixture",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--artifact-reader",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original assertions")
    inputs=[Path(__file__),HERE/"binding.py",HERE/"basis-binding2841.py",HERE/"basis-binding2848.py",
            HERE/"binding-inverse.json",a.reference]
    producer_before={str(x):pin(x) for x in inputs}
    fixture_before=census(a.basis_fixture)
    proof=json.loads((HERE/"binding-inverse.json").read_bytes())
    source=(HERE/"binding.py").read_text()
    for change in reversed(proof["substitutions"]):
        need(source.count(change["after"])==change["count"],"every binding inverse replacement count")
        source=source.replace(change["after"],change["before"])
    need(source.encode()==(HERE/"basis-binding2848.py").read_bytes(),
         "entire complete original build binding source inverse")
    need(pin(HERE/"binding.py")["sha256"]==BINDING_SHA,"fixed actual2849 full binder")
    a.output.mkdir(parents=True,exist_ok=False)
    fixture=a.output/"fixture";shutil.copytree(a.basis_fixture,fixture)
    original_binding=fixture/"binding.py"
    need(original_binding.read_bytes()==(HERE/"basis-binding2841.py").read_bytes(),
         "unchanged original2841 binding before explicit successor replacement")
    original_binding.rename(fixture/"basis-binding2841.py")
    shutil.copy2(HERE/"binding.py",original_binding)
    need(pin(fixture/"run-native.py")["sha256"]==ORIGINAL_DRIVER_SHA,
         "entire original native4 driver unchanged")
    original=load(fixture/"run-native.py","typedleaf2849_entire_original_four_case_driver")
    original.BINDING_SHA=BINDING_SHA
    original_argv=sys.argv
    try:
        sys.argv=[str(fixture/"run-native.py"),"--build",str(a.build),
            "--artifact-reader",str(a.artifact_reader),"--reference",str(a.reference),
            "--output",str(a.output/"native4-v1")]
        original.main()
    finally:
        sys.argv=original_argv
    result=json.loads((a.output/"summary.json").read_bytes())
    need(result["status"]=="PASS_ACTUAL_ZERO_POSITIVE_OVERLAP4"
         and result["cases"]==4 and result["failed_cases"]==0
         and all(x["backward_status"]==0 and x["all_gradient_bits_and_versions_match"] is True
                 for x in result["rows"]),"all original four exact numerical and Version assertions")
    snapshots=json.loads((a.output/"native4-v1/owner-snapshots.json").read_bytes())
    identities={}
    for path in sorted((a.output/"native4-v1/owners").glob("*.bin.gz")):
        digest=hashlib.sha256();size=0
        with gzip.open(path,"rb") as stream:
            while True:
                chunk=stream.read(1024*1024)
                if not chunk:break
                digest.update(chunk);size+=len(chunk)
        need(digest.hexdigest()==path.name[:-7],"entire original unique Owner SHA256 and gzip CRC/EOF")
        identities[digest.hexdigest()]=size
    need(all(identities[x["sha256"]]==x["bytes"] for x in snapshots),
         "all complete original Owner observations bound to exact stored bytes")
    need(producer_before=={str(x):pin(x) for x in inputs} and fixture_before==census(a.basis_fixture),
         "all fixed producer, reference and original fixture bytes unchanged")
    readback=dict(status="PASS_ALL_COMPLETE_UNIQUE_OWNER_SHA256_GZIP_CRC_EOF",
        observations=len(snapshots),logical_bytes=sum(x["bytes"] for x in snapshots),
        unique_files=len(identities),unique_uncompressed_bytes=sum(identities.values()))
    save(a.output/"complete-owner-readback.json",readback)
    report=dict(status="PASS_ACTUAL_TYPED_LEAF2849_ORIGINAL4",
        cases=4,backward_calls=4,source=result["source"],native=result["native"],
        original_native_driver=pin(fixture/"run-native.py"),binding=pin(HERE/"binding.py"),
        whole_original_binding_source_inverse=True,
        every_original_numerical_Version_held_release_and_Owner_assertion_unchanged=True,
        complete_actual_native_artifact_binding_before_after=True,
        original_fresh_Torch_reference_reused_by_exact_bytes=True,Torch_executed_again=False,
        complete_private_environment_qualification_transferred=False,
        owner_readback=readback,original_result=pin(a.output/"summary.json"),
        inputs_before=producer_before,inputs_after=producer_before,
        original_fixture_before=fixture_before,original_fixture_after=fixture_before,
        full_pytorch_rewrite_complete=False)
    save(a.output/"qualification.json",report)
    print(json.dumps({k:report[k] for k in ["status","cases","backward_calls","source","native","owner_readback"]}),flush=True)

if __name__=="__main__":main()

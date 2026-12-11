#!/usr/bin/env python3
"""Create-only explicit resource-only derivative metadata and exact source contract."""
import argparse
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def put(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    return sha(raw)
def main():
    need=sys.version_info[:2]==(3,12) and __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert need
    paths={}
    old=ROOT/"tools/current_runtime/gelu_f32_qualification1173"
    for name in ("qualify.py","read_record.py"):
        before=(old/name).read_bytes();after=(HERE/name).read_bytes();ast.parse(before);ast.parse(after)
        rows=[];original=before.splitlines(keepends=True);derived=after.splitlines(keepends=True)
        old_offsets=[0];new_offsets=[0]
        for line in original:old_offsets.append(old_offsets[-1]+len(line))
        for line in derived:new_offsets.append(new_offsets[-1]+len(line))
        for tag,i,j,k,l in difflib.SequenceMatcher(None,original,derived,autojunk=False).get_opcodes():
            a,b=old_offsets[i],old_offsets[j];c,d=new_offsets[k],new_offsets[l]
            rows.append(dict(kind=tag,before_start=a,before_end=b,after_start=c,after_end=d,
                             before_hex=before[a:b].hex(),after_hex=after[c:d].hex()))
        assert b"".join(bytes.fromhex(r["before_hex"]) for r in rows)==before
        assert b"".join(bytes.fromhex(r["after_hex"]) for r in rows)==after
        paths[name]=dict(original_path=str(old/name),before_sha256=sha(before),before_bytes=len(before),
            before_full_text=before.decode(),after_sha256=sha(after),after_bytes=len(after),segments=rows)
    put(HERE/"framework-derivation.json",dict(schema="heptatorch.resource-only-framework-whole-file-derivatives.v1",
        scope="Explicit new four-resource-only execution; original main/lifecycle execution is neither rerun nor reclassified.",
        original_files_modified=False,native_semantics_modified=False,files=paths))
    spec=importlib.util.spec_from_file_location("sealed_capacity",HERE/"capacity.py")
    cap=importlib.util.module_from_spec(spec);sys.modules[spec.name]=cap;spec.loader.exec_module(cap)
    b1=B/"integrated-activation1173/cold-v1/two-cold/native-1";b2=B/"integrated-activation1173/cold-v1/two-cold/native-2"
    profile=dict(source_sha256=cap.SOURCE,native_sha256=cap.NATIVE,functions=1173,
        build_directory=str(b1),second_build_directory=str(b2),
        build_sha256="41f03e9e3584f94b794c2493bb13bdf7afb85f1420d9101a0a1494e31a29beb2",
        second_build_sha256="5802a49fb1d287f20f55f02e343a799a2f87f36a22e1de34a43f90db68d79774")
    authority=cap.authority(profile);put(HERE/"allocator-authority.json",authority)
    names=("capacity.py","capacity-header-derivation.json","gelu_controls.py","gelu_resources.py",
        "celu_controls.py","celu_resources.py","derivation.json","support.py","qualify.py","read_record.py",
        "source_controls.py","seal.py","framework-derivation.json","allocator-authority.json",
        "ALLOCATION_ACCOUNTING.md","README.md")
    assert len(names)==len(set(names))
    inputs={name:sha((HERE/name).read_bytes()) for name in names}
    for name in names:
        if name.endswith(".py"):ast.parse((HERE/name).read_bytes())
    result=dict(schema="heptatorch.activation1173.capacity-aware-resource-fixture.v2",
        native_source_sha256=cap.SOURCE,native_sha256=cap.NATIVE,functions=1173,
        local_inputs=inputs,resource_cases_per_operator=4,operators=["gelu","celu"],
        oracle_python=str(B/"native-activation-oracle-v1/oracle/bin/python"),
        oracle_lock=str(B/"native-activation-oracle-v1/strict-oracle.lock"),
        original_fixed_65536_window_changed=True,original_success_or_failure_reclassified=False,
        native_runtime_changed=False,main_matrix_rerun=False,lifecycle_rerun=False,
        original_pressure_loop_maximum=128,successful_pressure_required=True,
        whole_original_Owner_rollback_and_recovery_preserved=True,
        original_margin_bytes=65536,buffer_header_bytes=16,scratch_payload_bytes=5056,
        native_page_bytes_required=4096,capacity_policy=cap.POLICY,
        budget_adaptive_retries_allowed=False,window_override_allowed=False,
        new_native_qualification_complete=False,full_pytorch_rewrite_complete=False)
    pin=put(HERE/"source-contract.json",result)
    print(json.dumps(dict(status="SOURCE_CONTRACT_WRITTEN_NO_NATIVE_EXECUTION",source_contract_sha256=pin,
        local_files=len(inputs),qualifier_sha256=inputs["qualify.py"],reader_sha256=inputs["read_record.py"])),flush=True)
if __name__=="__main__":main()

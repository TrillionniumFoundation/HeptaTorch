#!/usr/bin/env python3
"""Synthetic refusal controls for the production backward-resource trace predicates."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
PIN="c156000a78316d5c2ad6443e78e8c91f93b4d55d88ecb77078e99d32ab105c27"
QUALIFIER="1eb8de53dd0fea10fe002dc76cc5f3883f2c0b44a6e9135ae1136331d56e7d90"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source controls")
    path=HERE/"read_backward_resource.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("complete production trace reader")
    spec=importlib.util.spec_from_file_location("actual_backward_trace_predicates",path)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    target=HERE.parent/"silu_fma_f32/qualify_backward_resource.py"
    original=target.read_bytes()
    m.need(hashlib.sha256(original).hexdigest()==QUALIFIER,"entire actual resource observer source")
    contract=m.source_process_contract(original)
    m.need(contract==dict(path="native-backward-resource",family="silu-real-backward-OOM",first_case=0,cases=1),
           "source parser accepts the original actual resource contract")
    tx="a"*64;pressure="b"*64
    def row(frame,phase,status=0,records=None,digest="c"*64):
        return dict(frame=frame,phase=phase,status=status,records=records or [],request_sha256=digest)
    first_root=dict(opcode=11,value=256,payload=b"f"*1024)
    frames=[
        row(1,"backward-resource-create",records=[first_root]),
        row(2,"backward-resource-create",records=[dict(opcode=91,value=101)]),
        row(3,"backward-resource-pressure",3,digest=pressure),
        row(4,"backward-resource-transaction-refusal",3,digest=tx),
        row(5,"backward-resource-check-rollback",records=[dict(opcode=91,value=101)]),
        row(6,"backward-resource-check-rollback",records=[dict(first_root)]),
        row(7,"backward-resource-recovery",records=[dict(opcode=95,value=111),dict(opcode=29,value=1)],digest=tx),
        row(8,"backward-resource-recovery",records=[dict(opcode=91,value=102)]),
        row(9,"backward-resource-recovery",records=[dict(opcode=11,value=256,payload=b"s"*1024)]),
    ]
    resource=dict(status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM",shape=[256,256],
        input_strides=[0,1],seed_strides=[1,256],status_code=3,
        complete_owner_transaction_rollback=True,prior_root_gradient_preserved=True,
        prior_retained_handle_preserved=True,in_place_marker_data_and_version_rollback=True,
        same_transaction_recovery=True,failure_frame=4,request_sha256=tx,
        pressure_refusal=dict(attempt=1,frame=3,status=3),pressure_allocations=0,native_limit_bytes=1089536)
    before=b"Max address space         unlimited            unlimited            bytes\n"
    restricted=b"Max address space         1089536              unlimited            bytes\n"
    status=b"Pid:\t12345\nVmSize:\t1000 kB\n"
    process=dict(pid=12345)
    def fixture():return copy.deepcopy([resource,frames,process,before,restricted,before,status])
    positive=m.inspect_trace(*fixture())
    m.need(positive["resource_numerical_predicates_replayed"] is False,"synthetic positive never claims numerical replay")
    controls=[]
    def reject(name,mutate):
        values=fixture();mutate(values)
        try:m.inspect_trace(*values)
        except (AssertionError,ValueError,KeyError,IndexError):
            controls.append(dict(control=name,rejected=True))
        else:raise AssertionError("damaged synthetic resource record accepted: "+name)
    reject("missing-failure-frame",lambda v:v[0].update(failure_frame=99))
    reject("wrong-failure-status",lambda v:v[1][3].update(status=0))
    reject("records-on-refusal",lambda v:v[1][3].update(records=[dict(opcode=29,value=1)]))
    reject("changed-failed-request",lambda v:v[1][3].update(request_sha256="d"*64))
    reject("missing-identical-recovery",lambda v:v[1][6].update(request_sha256="e"*64))
    reject("wrong-recovery-opcode",lambda v:v[1][6]["records"][1].update(opcode=11))
    reject("failed-recovery-result",lambda v:v[1][6]["records"][1].update(value=0))
    reject("pressure-bound-expanded",lambda v:v[0]["pressure_refusal"].update(attempt=129))
    reject("wrong-pressure-allocation-count",lambda v:v[0].update(pressure_allocations=1))
    reject("extra-unreported-refusal",lambda v:v[1].append(row(10,"unreported",3)))
    reject("old-retained-alias-changed",lambda v:v[1][4]["records"][0].update(value=103))
    reject("recovery-reused-live-old-token",lambda v:v[1][7]["records"][0].update(value=101))
    reject("old-root-bytes-changed",lambda v:v[1][5]["records"][0].update(payload=b"changed"))
    reject("wrong-root-gradient-extent",lambda v:v[1][8]["records"][0].update(value=255))
    reject("truncated-preserved-root-payload",lambda v:[v[1][i]["records"][0].update(payload=b"truncated") for i in (0,5)])
    reject("limits-not-restored",lambda v:v.__setitem__(5,v[5]+b"\n"))
    reject("changed-restricted-soft-limit",lambda v:v.__setitem__(4,v[4].replace(b"1089536",b"1089537")))
    reject("changed-restricted-hard-limit",lambda v:v.__setitem__(4,v[4].replace(b"unlimited",b"1090000")))
    reject("wrong-native-PID",lambda v:v.__setitem__(6,v[6].replace(b"12345",b"54321")))
    reject("wrong-native-VmSize",lambda v:v.__setitem__(6,v[6].replace(b"1000",b"1001")))
    reject("wrong-native-memory-unit",lambda v:v.__setitem__(6,v[6].replace(b"kB",b"MB")))
    source_controls=[]
    mutations=[
      ("extra-resource-case",original.replace(b'"silu-real-backward-OOM",0,1)',b'"silu-real-backward-OOM",0,2)',1)),
      ("dynamic-capture-directory",original.replace(b'args.output/"native-backward-resource"',b'args.output/dynamic_directory',1)),
      ("changed-process-family",original.replace(b'"silu-real-backward-OOM"',b'"different-resource"',1)),
    ]
    for name,changed in mutations:
        m.need(changed!=original,"each actual source mutation changes whole observer bytes")
        try:m.source_process_contract(changed)
        except (AssertionError,ValueError,TypeError):source_controls.append(dict(control=name,rejected=True))
        else:raise AssertionError("changed actual observer contract accepted")
    m.need(len(controls)==21 and len(source_controls)==3,"all24 production trace/source refusals")
    m.need(path.read_bytes()==raw and target.read_bytes()==original,"complete source bytes unchanged")
    args.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.activation-resource.backward-read-controls.v1",
        status="PASS_SOURCE_AND_SYNTHETIC_REFUSAL_CONTROLS_ONLY",
        reader_sha256=PIN,actual_qualifier_sha256=QUALIFIER,
        trace_controls=controls,source_controls=source_controls,rejected=24,
        positive_synthetic_trace_only=True,complete_positive_actual_resource_readback_performed=False,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],rejected=report["rejected"],reader_sha256=PIN)),flush=True)


if __name__=="__main__":main()

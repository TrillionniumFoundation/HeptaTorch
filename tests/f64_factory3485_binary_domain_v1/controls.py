"""Independent semantic controls for the actual3485 binary source reader."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

def need(ok,message):
    if not ok: raise ValueError("binary controls: "+message)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--consumer",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--canonical",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        "asserted isolated execution")
    need(not a.output.exists(),"independent control output")
    spec=importlib.util.spec_from_file_location("_binary3485_controlled_consumer",a.consumer)
    m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m
    spec.loader.exec_module(m)
    paths=[a.consumer,a.source,a.canonical,a.consumer.parent/"command_routes_basis.py",
        a.consumer.parent/"bounded_guard.py",Path(__file__)]
    before={str(p):m.snapshot(p) for p in paths}
    raw,oldraw=a.source.read_bytes(),a.canonical.read_bytes()
    proof=m.prove(raw,oldraw)
    need(proof["complete_cells"]==578 and proof["full_original35_qualified"] is False,
        "independent actual complete positive proof")
    actual,old=m.functions(raw),m.functions(oldraw)
    basis=m.helper("command_routes_basis.py",m.BASIS,"_binary3485_controls_basis")
    guard=m.helper("bounded_guard.py",m.GUARD,"_binary3485_controls_guard")
    controls=[
        ("actual-return-identity","binary",'  ret(v59)\n','  ret(previous_left)\n'),
        ("actual-first-validation-argument","binary",
            'call(start_s,start_left) {"function":"valid"}',
            'call(start_s,start_right) {"function":"valid"}'),
        ("actual-second-validation-skipped","binary",
            '  v4:u64 = call(right_valid_s,right_valid_right) {"function":"valid"}\n',
            '  v4:u64 = const() {"value":1}\n'),
        ("actual-f64-guard-selects-original-f32","binary",
            '  v17:u64 = const() {"value":4}\n','  v17:u64 = const() {"value":0}\n'),
        ("actual-ad-guard-accepts-unselected","binary",
            '  v37:bool = bool.and(v36,v33)\n','  v37:bool = bool.or(v36,v33)\n'),
        ("actual-delegate-argument-order","binary",
            'call(previous_s,previous_operation,previous_left,previous_right) {"function":"f64binaryad_previous_binary"}',
            'call(previous_s,previous_operation,previous_right,previous_left) {"function":"f64binaryad_previous_binary"}'),
        ("actual-undeclared-extra-write","binary",
            '  v59:u64 = call(previous_s,previous_operation,previous_left,previous_right)',
            '  changed_write:u64 = call(previous_s,previous_operation,previous_left) {"function":"putw"}\n'
            '  v59:u64 = call(previous_s,previous_operation,previous_left,previous_right)'),
        ("actual-fallback-chain-shortened","f64binaryad_previous_binary",
            '"function":"f64inplacead_previous_binary"','"function":"halfscalar2975_previous_binary"'),
        ("retained-original-call-changed",m.RETAINED,
            'call(s5,o5,l5,r5) {"function":"public_f64_binary"}',
            'call(s5,o5,r5,l5) {"function":"public_f64_binary"}'),
        ("retained-original-arithmetic-changed",m.RETAINED,
            '  onea:u64 = const() {"value":1}\n','  onea:u64 = const() {"value":2}\n'),
        ("original-validity-body-changed","rankn_previous_valid",
            '  v39:u64 = const() {"value":1}\n','  v39:u64 = const() {"value":0}\n'),
        ("original-error-return-changed","terror",
            '  v13:u64 = const() {"value":0}\n','  v13:u64 = const() {"value":1}\n'),
        ("original-read-body-changed","getw",
            '  v20:u8 = buffer.load(v10,v19)\n','  v20:u8 = const() {"value":0}\n'),
        ("retained-original-computation-changed","public_f64_binary",
            '  ','   '),
    ]
    outcomes=[]
    for label,name,before_text,after_text in controls:
        current=actual[name]
        oldpart,newpart=before_text.encode(),after_text.encode()
        need(oldpart in current and oldpart!=newpart,"meaningful source control")
        if label!="retained-original-computation-changed":
            need(current.count(oldpart)==1,"one exact controlled region: "+label)
        changed=current.replace(oldpart,newpart,1)
        if label=="actual-f64-guard-selects-original-f32":
            right_old=b'  v22:u64 = const() {"value":4}\n'
            right_new=b'  v22:u64 = const() {"value":0}\n'
            need(changed.count(right_old)==1,"complete second F64 dtype guard control")
            changed=changed.replace(right_old,right_new,1)
        altered=dict(actual)
        altered[name]=changed
        try:
            m.prove_bodies(altered,old,basis,guard)
        except ValueError as exc:
            outcome=dict(label=label,function=name,status="REJECTED",error=str(exc),
                original=m.identity(current),changed=m.identity(changed),
                original_complete_body=current.decode(),changed_complete_body=changed.decode())
        else:
            raise ValueError("reader incorrectly accepted semantic control: "+label)
        outcomes.append(outcome)
    for label,candidate in (("changed-complete-source",raw+b"\n"),("truncated-complete-source",raw[:-1])):
        try:
            m.prove(candidate,oldraw)
        except ValueError as exc:
            outcomes.append(dict(label=label,status="REJECTED",error=str(exc),changed=m.identity(candidate)))
        else:
            raise ValueError("reader accepted unpinned complete source: "+label)
    after={str(p):m.snapshot(p) for p in paths}
    need(before==after,"all complete input files unchanged after memory-only controls")
    report=dict(schema="heptatorch.f64-factory3485.binary-domain-controls.v1",
        status="PASS_SOURCE_READER_CONTROLS_ONLY",positive=1,semantic_rejections=len(controls),
        whole_source_rejections=2,total_rejections=len(outcomes),outcomes=outcomes,
        positive_complete_cells=proof["complete_cells"],source_sha256=m.SOURCE,
        whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,full_original35_qualified=False,
        positive_proof_sha256=m.sha((json.dumps(proof,sort_keys=True,indent=2)+"\n").encode()))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as stream:stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],positive=1,rejections=len(outcomes),
        report=m.snapshot(a.output)),sort_keys=True))

if __name__=="__main__":main()

